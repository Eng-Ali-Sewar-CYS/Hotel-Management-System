from app import create_app, db
from app.services.customer_service import CustomerService
from app.services.camera_service import CameraService

app = create_app('development')
with app.app_context():
    print("Starting data encryption migration...")
    
    customers_count = CustomerService.encrypt_existing_data()
    print(f"Encrypted {customers_count} customer records.")
    
    cameras_count = CameraService.encrypt_existing_cameras()
    print(f"Encrypted {cameras_count} camera records.")
    
    print("Migration completed successfully.")
