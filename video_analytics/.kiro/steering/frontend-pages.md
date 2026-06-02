# Frontend Pages & Components

## Tech Stack
- React 18 + TypeScript + Vite
- TailwindCSS + custom CSS variables in `styles/cyberpunk.css`
- React Router v6 (lazy-loaded pages)
- Axios for API calls (`api/index.ts`)
- react-hot-toast for notifications

## Routes (App.tsx)
```
/                    → Login
/login               → Login
/dashboard           → Dashboard (new advanced version)
/autonomous-ops      → AutonomousOps (AI command center)
/cameras             → Cameras (add/configure/start)
/alerts              → Alerts (view/manage)
/monitoring          → Monitoring (live feeds)
/intelligence        → UnifiedIntelligence (Behavior + Retail tabs)
/behavior            → UnifiedIntelligence (same)
/shoplifting         → ShopliftingAnalysis (review queue + training)
/analytics           → Analytics (charts)
/reports             → Reports
/settings            → Settings
/super-dashboard     → SuperDashboard (company management)
```

## Pages

### Dashboard.tsx (NEW - advanced)
- Polls: `getDashboardStats()` + `getAlertAnalytics(days)` every 15s
- Shows: stat cards, daily trend sparkline, alert type breakdown, camera breakdown, recent alerts, behavior summary
- Alert detail modal with image

### AutonomousOps.tsx
- Polls: `getAutonomousOpsSnapshot(params)` every 7s
- Works OFFLINE with simulated data when backend down
- Sections: store map zones, risk score, scenario controls, AI agent swarm, evidence graph, playbook, timeline
- How to use: click zone → run scenario → adjust sliders → follow playbook

### Cameras.tsx
- Tabs: Basic, Detection, Industry, Advanced, Notifications
- Industry tab: `IndustryFeatureToggles` component (dynamic from `/industry/{mode}/features`)
- Start/stop camera with status polling (30 attempts × 2s)
- Camera type: rtsp, usb, file, http

### Monitoring.tsx
- Grid: 1x1, 2x2, 3x3, 4x4
- Stream: `<img src="/api/stream/{id}?with_detections=true">`
- Polls `/stream/{id}/detections` every 1.5s for stats overlay
- Zone drawing: click "Draw Zones" → drag to create presence zones

### Alerts.tsx
- Polls every 5s
- Filters: status, type
- Alert detail modal with image from `/alert-images/{filename}`
- Bulk actions: acknowledge all

### ShopliftingAnalysis.tsx
- Tabs: Live Cameras, Manual Review, Video Analysis, Auto-Training
- Manual Review: 3 buttons per frame:
  - "Confirm Shoplifting + Train" → POST /shoplifting/confirm/{id}/approve
  - "False Positive + Train Normal" → POST /shoplifting/confirm/{id}/false-positive
  - "Skip (no training)" → POST /shoplifting/confirm/{id}/dismiss
- Frames persist on disk (survive backend restart)

### UnifiedIntelligence.tsx
- Tab container for BehaviorIntelligence + RetailIntelligence
- Scroll-spy navigation between sections

### BehaviorIntelligence.tsx
- Tabs: Overview, Live Tracking, Event History, Notifications
- Live Tracking: polls `/behavior/tracked-persons` every 2s
- Shows PersonCard with risk bars, actions, zone info

## Key Components
```
CyberLayout.tsx          Sidebar nav with desc tooltips, logout
ProtectedRoute.tsx       Checks localStorage.authToken
IndustryFeatureToggles   Dynamic toggles from /industry/{mode}/features
```

## API Client (api/index.ts)
- Base: `/api` (proxied to localhost:8000 by Vite)
- Auth: `Authorization: Bearer {localStorage.authToken}`
- 401 handler: clears token, redirects to /login (with isRedirecting guard)
- Key exports: getCameras, getAlerts, startCamera, getAutonomousOpsSnapshot, getIndustries, etc.

## State Management
- No Redux — local useState + useEffect polling
- Auth state: localStorage (authToken, user JSON)
- Theme: ThemeContext (dark/light)

## CSS Variables (cyberpunk.css)
```css
--app-bg-obsidian       main background
--app-bg-surface        card background
--app-border-glass      subtle border
--app-accent-primary    cyan (#38bdf8)
--app-success           green (#10b981)
--app-danger            red (#ef4444)
```

## Build
```bash
cd video_analytics/frontend
npm run dev      # dev server port 5173 (HMR)
npm run build    # production build to dist/
```
NOTE: Path has spaces — run from terminal manually, not via tool cwd.
