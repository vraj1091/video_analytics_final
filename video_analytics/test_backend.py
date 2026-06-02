import sys, os
sys.path.insert(0, 'video_analytics/backend')
os.chdir('video_analytics/backend')

errors = []

try:
    from app.routes import cameras_router
    print("cameras_router OK")
except Exception as e:
    errors.append(f"cameras_router: {e}")

try:
    from app.routes import industry_router
    print("industry_router OK")
except Exception as e:
    errors.append(f"industry_router: {e}")

try:
    from app.services.integrated_detection_service import integrated_detection_service
    print("integrated_detection_service OK")
except Exception as e:
    errors.append(f"integrated_detection_service: {e}")
    import traceback; traceback.print_exc()

try:
    from app.services.autonomous_ops_service import get_autonomous_ops_service
    print("autonomous_ops_service OK")
except Exception as e:
    errors.append(f"autonomous_ops_service: {e}")
    import traceback; traceback.print_exc()

if errors:
    print("\nERRORS:")
    for e in errors:
        print(f"  - {e}")
else:
    print("\nAll imports OK - backend should start cleanly")
