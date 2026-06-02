-- Retail identity and incident schema
-- Target runtime: PostgreSQL 16+ with pgvector

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS identity_subjects (
    subject_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    external_subject_key TEXT UNIQUE,
    canonical_face_image_path TEXT,
    canonical_body_image_path TEXT,
    first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    total_visits INTEGER NOT NULL DEFAULT 0,
    suspicious_visits INTEGER NOT NULL DEFAULT 0,
    confirmed_incidents INTEGER NOT NULL DEFAULT 0,
    confirmed_shoplifting_incidents INTEGER NOT NULL DEFAULT 0,
    risk_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    watchlist_status TEXT NOT NULL DEFAULT 'clear',
    watchlist_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT identity_subjects_watchlist_status_chk
        CHECK (watchlist_status IN ('clear', 'watch', 'blacklisted'))
);

CREATE TABLE IF NOT EXISTS subject_embeddings (
    embedding_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL REFERENCES identity_subjects(subject_id) ON DELETE CASCADE,
    modality TEXT NOT NULL,
    model_name TEXT NOT NULL,
    embedding vector(512) NOT NULL,
    quality_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    capture_camera_id INTEGER,
    source_visit_id UUID,
    source_track_id UUID,
    image_path TEXT,
    is_canonical BOOLEAN NOT NULL DEFAULT FALSE,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT subject_embeddings_modality_chk
        CHECK (modality IN ('face', 'body', 'fusion'))
);

CREATE INDEX IF NOT EXISTS idx_subject_embeddings_subject_id
    ON subject_embeddings(subject_id);

CREATE INDEX IF NOT EXISTS idx_subject_embeddings_face_hnsw
    ON subject_embeddings USING hnsw (embedding vector_cosine_ops)
    WHERE modality = 'face';

CREATE INDEX IF NOT EXISTS idx_subject_embeddings_body_hnsw
    ON subject_embeddings USING hnsw (embedding vector_cosine_ops)
    WHERE modality = 'body';

CREATE TABLE IF NOT EXISTS store_visits (
    visit_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID REFERENCES identity_subjects(subject_id),
    store_id INTEGER NOT NULL,
    entry_camera_id INTEGER,
    exit_camera_id INTEGER,
    entry_time TIMESTAMPTZ NOT NULL,
    exit_time TIMESTAMPTZ,
    entry_identity_confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    exit_identity_confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    final_visit_risk DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    final_disposition TEXT NOT NULL DEFAULT 'open',
    pos_transaction_id UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT store_visits_disposition_chk
        CHECK (final_disposition IN ('open', 'cleared', 'review', 'incident_confirmed'))
);

CREATE INDEX IF NOT EXISTS idx_store_visits_subject_time
    ON store_visits(subject_id, entry_time DESC);

CREATE TABLE IF NOT EXISTS camera_tracks (
    track_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    visit_id UUID REFERENCES store_visits(visit_id) ON DELETE CASCADE,
    subject_id UUID REFERENCES identity_subjects(subject_id),
    camera_id INTEGER NOT NULL,
    local_track_id BIGINT NOT NULL,
    started_at TIMESTAMPTZ NOT NULL,
    ended_at TIMESTAMPTZ,
    avg_track_confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    avg_reid_confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    path_length_pixels DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    dwell_seconds DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    zone_sequence JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_camera_tracks_unique_local
    ON camera_tracks(camera_id, local_track_id, started_at);

CREATE TABLE IF NOT EXISTS track_observations (
    observation_id BIGSERIAL PRIMARY KEY,
    track_id UUID NOT NULL REFERENCES camera_tracks(track_id) ON DELETE CASCADE,
    observed_at TIMESTAMPTZ NOT NULL,
    bbox_x1 INTEGER NOT NULL,
    bbox_y1 INTEGER NOT NULL,
    bbox_x2 INTEGER NOT NULL,
    bbox_y2 INTEGER NOT NULL,
    center_x DOUBLE PRECISION NOT NULL,
    center_y DOUBLE PRECISION NOT NULL,
    detection_confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    pose_summary JSONB NOT NULL DEFAULT '{}'::jsonb,
    carry_state JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_track_observations_track_time
    ON track_observations(track_id, observed_at);

CREATE TABLE IF NOT EXISTS shelf_interactions (
    interaction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    visit_id UUID REFERENCES store_visits(visit_id) ON DELETE CASCADE,
    subject_id UUID REFERENCES identity_subjects(subject_id),
    track_id UUID REFERENCES camera_tracks(track_id) ON DELETE SET NULL,
    camera_id INTEGER NOT NULL,
    zone_id INTEGER,
    product_sku TEXT,
    interaction_type TEXT NOT NULL,
    started_at TIMESTAMPTZ NOT NULL,
    ended_at TIMESTAMPTZ,
    confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    model_version TEXT,
    evidence_clip_path TEXT,
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT shelf_interactions_type_chk
        CHECK (
            interaction_type IN (
                'approach_shelf',
                'hand_to_shelf',
                'product_pickup',
                'product_return',
                'bag_near_item',
                'concealment',
                'cart_transfer'
            )
        )
);

CREATE INDEX IF NOT EXISTS idx_shelf_interactions_subject_time
    ON shelf_interactions(subject_id, started_at DESC);

CREATE TABLE IF NOT EXISTS exit_assessments (
    exit_assessment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    visit_id UUID NOT NULL REFERENCES store_visits(visit_id) ON DELETE CASCADE,
    subject_id UUID REFERENCES identity_subjects(subject_id),
    exit_camera_id INTEGER NOT NULL,
    assessed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    identity_confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    carry_item_confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    unpaid_item_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    pos_match_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    suspicious_exit_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    decision TEXT NOT NULL DEFAULT 'review',
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT exit_assessments_decision_chk
        CHECK (decision IN ('clear', 'review', 'hold', 'confirmed_incident'))
);

CREATE TABLE IF NOT EXISTS incidents (
    incident_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    visit_id UUID REFERENCES store_visits(visit_id) ON DELETE CASCADE,
    subject_id UUID REFERENCES identity_subjects(subject_id),
    incident_type TEXT NOT NULL,
    severity TEXT NOT NULL DEFAULT 'high',
    detection_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    confirmed_at TIMESTAMPTZ,
    status TEXT NOT NULL DEFAULT 'open',
    confirmation_source TEXT NOT NULL DEFAULT 'model_review',
    model_risk_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    operator_verdict TEXT,
    operator_notes TEXT,
    evidence_clip_path TEXT,
    evidence_frame_path TEXT,
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT incidents_type_chk
        CHECK (incident_type IN ('shoplifting', 'suspicious_behavior', 'unpaid_exit')),
    CONSTRAINT incidents_severity_chk
        CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    CONSTRAINT incidents_status_chk
        CHECK (status IN ('open', 'dismissed', 'confirmed', 'escalated'))
);

CREATE INDEX IF NOT EXISTS idx_incidents_subject_time
    ON incidents(subject_id, detection_time DESC);

CREATE TABLE IF NOT EXISTS pos_transactions (
    pos_transaction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    visit_id UUID REFERENCES store_visits(visit_id) ON DELETE SET NULL,
    store_id INTEGER NOT NULL,
    register_id TEXT,
    transaction_time TIMESTAMPTZ NOT NULL,
    basket_value NUMERIC(12,2) NOT NULL DEFAULT 0.00,
    line_items JSONB NOT NULL DEFAULT '[]'::jsonb,
    raw_payload JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS watchlist_entries (
    watchlist_entry_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL REFERENCES identity_subjects(subject_id) ON DELETE CASCADE,
    status TEXT NOT NULL,
    reason TEXT NOT NULL,
    triggered_by_incident_id UUID REFERENCES incidents(incident_id) ON DELETE SET NULL,
    triggered_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    manual_review_required BOOLEAN NOT NULL DEFAULT TRUE,
    notes TEXT,
    created_by TEXT,
    CONSTRAINT watchlist_entries_status_chk
        CHECK (status IN ('watch', 'blacklisted', 'cleared'))
);

CREATE INDEX IF NOT EXISTS idx_watchlist_entries_subject_status
    ON watchlist_entries(subject_id, status);

CREATE TABLE IF NOT EXISTS alert_audit (
    alert_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    incident_id UUID REFERENCES incidents(incident_id) ON DELETE SET NULL,
    visit_id UUID REFERENCES store_visits(visit_id) ON DELETE SET NULL,
    subject_id UUID REFERENCES identity_subjects(subject_id) ON DELETE SET NULL,
    camera_id INTEGER,
    alert_type TEXT NOT NULL,
    alert_channel TEXT NOT NULL,
    sent_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    delivery_status TEXT NOT NULL DEFAULT 'sent',
    payload JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_alert_audit_subject_time
    ON alert_audit(subject_id, sent_at DESC);
