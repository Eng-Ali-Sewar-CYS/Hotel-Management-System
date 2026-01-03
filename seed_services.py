from app import create_app, db
from app.models.service_item import ServiceItem

app = create_app()

def seed_services():
    with app.app_context():
        # إنشاء الجدول إذا لم يكن موجوداً
        db.create_all()
        
        # التحقق مما إذا كانت البيانات موجودة
        if ServiceItem.query.first():
            print("Services already seeded.")
            return

        items = [
            ServiceItem(name='برجر كلاسيك', price=45.0, category='food', description='برجر لحم فاخر مع الجبن والخس', image_url='burger.png'),
            ServiceItem(name='بيتزا بيبروني', price=55.0, category='food', description='بيتزا إيطالية مع شرائح البيبروني', image_url='pizza.png'),
            ServiceItem(name='سلطة سيزر', price=30.0, category='food', description='خس طازج مع صوص السيزر والدجاج', image_url='salad.png'),
            ServiceItem(name='عصير برتقال', price=15.0, category='drink', description='عصير برتقال طازج 100%', image_url='juice.png'),
            ServiceItem(name='قهوة سوداء', price=12.0, category='drink', description='قهوة مختصة ساخنة', image_url='coffee.png'),
            ServiceItem(name='غسيل وكي مستعجل', price=25.0, category='housekeeping', description='خدمة غسيل وكي خلال ساعتين', image_url='laundry.png'),
            ServiceItem(name='تنظيف الغرفة', price=0.0, category='housekeeping', description='طلب تنظيف الغرفة الآن', image_url='cleaning.png'),
        ]

        db.session.bulk_save_objects(items)
        db.session.commit()
        print(f"Added {len(items)} service items successfully!")

if __name__ == '__main__':
    seed_services()
