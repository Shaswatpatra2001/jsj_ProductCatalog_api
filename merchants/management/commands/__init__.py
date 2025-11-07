from django.core.management.base import BaseCommand
from merchants.models import Merchant
from products.models import Category, Product


class Command(BaseCommand):
    help = 'Load Odisha-specific sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Loading Odisha sample data...')
        
        # Create or get categories
        categories = {
            'handicrafts': Category.objects.get_or_create(
                name="Handicrafts",
                defaults={
                    'description': "Traditional Odisha handicrafts and artifacts"
                }
            )[0],
            'textiles': Category.objects.get_or_create(
                name="Textiles", 
                defaults={
                    'description': "Traditional Odisha textiles and fabrics"
                }
            )[0],
            'jewelry': Category.objects.get_or_create(
                name="Jewelry",
                defaults={
                    'description': "Traditional Odisha silver filigree jewelry"
                }
            )[0],
            'food': Category.objects.get_or_create(
                name="Food Products",
                defaults={
                    'description': "Traditional Odisha food items and sweets"
                }
            )[0],
            'paintings': Category.objects.get_or_create(
                name="Paintings",
                defaults={
                    'description': "Traditional Odisha paintings and art"
                }
            )[0]
        }

        # Create or get merchants from Odisha
        merchants = {
            'pattachitra': Merchant.objects.get_or_create(
                merchant_id="OD001",
                defaults={
                    'business_name': "Raghurajpur Pattachitra Artisans",
                    'contact_email': "raghurajpur.art@odisha.com",
                    'phone_number': "+916742345678",
                    'address': "Raghurajpur Village, Puri District, Odisha 752002",
                    'is_active': True
                }
            )[0],
            'sambalpuri': Merchant.objects.get_or_create(
                merchant_id="OD002",
                defaults={
                    'business_name': "Sambalpuri Weavers Cooperative",
                    'contact_email': "sambalpuri.weavers@odisha.com",
                    'phone_number': "+916743456789",
                    'address': "Sambalpur, Odisha 768001",
                    'is_active': True
                }
            )[0],
            'cuttack_filigree': Merchant.objects.get_or_create(
                merchant_id="OD003",
                defaults={
                    'business_name': "Cuttack Silver Filigree Works",
                    'contact_email': "cuttack.filigree@odisha.com", 
                    'phone_number': "+916712345678",
                    'address': "Cuttack, Odisha 753001",
                    'is_active': True
                }
            )[0],
            'odisha_foods': Merchant.objects.get_or_create(
                merchant_id="OD004",
                defaults={
                    'business_name': "Odisha Traditional Foods",
                    'contact_email': "odisha.foods@odisha.com",
                    'phone_number': "+916744567890",
                    'address': "Bhubaneswar, Odisha 751001",
                    'is_active': True
                }
            )[0],
            'stone_carving': Merchant.objects.get_or_create(
                merchant_id="OD005", 
                defaults={
                    'business_name': "Konark Stone Carving Arts",
                    'contact_email': "konark.stone@odisha.com",
                    'phone_number': "+916756789012",
                    'address': "Konark, Puri District, Odisha 752111",
                    'is_active': True
                }
            )[0]
        }

        # Create Odisha-specific products (update or create)
        products_data = [
            # Pattachitra products
            {
                'product_id': "PATT001",
                'merchant': merchants['pattachitra'],
                'product_name': "Traditional Pattachitra Painting - Jagannath",
                'description': "Authentic Pattachitra painting depicting Lord Jagannath, Balabhadra and Subhadra. Handmade by Raghurajpur artisans using natural colors.",
                'category': categories['paintings'],
                'price': 2500.00,
                'image_url': "https://example.com/pattachitra-jagannath.jpg",
                'stock_quantity': 15,
                'in_stock': True
            },
            {
                'product_id': "PATT002", 
                'merchant': merchants['pattachitra'],
                'product_name': "Palm Leaf Pattachitra Art",
                'description': "Intricate Pattachitra artwork on palm leaf, depicting scenes from Bhagavad Gita. Traditional Odisha craft.",
                'category': categories['handicrafts'],
                'price': 1800.00,
                'image_url': "https://example.com/palm-leaf-pattachitra.jpg",
                'stock_quantity': 20,
                'in_stock': True
            },

            # Sambalpuri textiles
            {
                'product_id': "SAMB001",
                'merchant': merchants['sambalpuri'],
                'product_name': "Sambalpuri Silk Saree - Traditional",
                'description': "Pure silk Sambalpuri saree with traditional bandha (tie-dye) patterns. Handwoven by master weavers.",
                'category': categories['textiles'],
                'price': 4500.00,
                'image_url': "https://example.com/sambalpuri-saree.jpg",
                'stock_quantity': 8,
                'in_stock': True
            },
            {
                'product_id': "SAMB002",
                'merchant': merchants['sambalpuri'], 
                'product_name': "Sambalpuri Cotton Stole",
                'description': "Handwoven cotton stole with traditional Sambalpuri motifs. Perfect for daily wear.",
                'category': categories['textiles'],
                'price': 850.00,
                'image_url': "https://example.com/sambalpuri-stole.jpg",
                'stock_quantity': 25,
                'in_stock': True
            },

            # Silver filigree jewelry
            {
                'product_id': "FILI001",
                'merchant': merchants['cuttack_filigree'],
                'product_name': "Silver Filigree Earrings - Tarakasi",
                'description': "Exquisite silver filigree (Tarakasi) earrings from Cuttack. Traditional Odisha craftsmanship.",
                'category': categories['jewelry'],
                'price': 3200.00,
                'image_url': "https://example.com/filigree-earrings.jpg",
                'stock_quantity': 12,
                'in_stock': True
            },
            {
                'product_id': "FILI002",
                'merchant': merchants['cuttack_filigree'],
                'product_name': "Silver Filigree Pendant Set",
                'description': "Beautiful silver filigree pendant with chain. Intricate Cuttack Tarakasi work.",
                'category': categories['jewelry'], 
                'price': 2800.00,
                'image_url': "https://example.com/filigree-pendant.jpg",
                'stock_quantity': 10,
                'in_stock': True
            },

            # Odisha food products
            {
                'product_id': "FOOD001",
                'merchant': merchants['odisha_foods'],
                'product_name': "Chenna Poda - Traditional Sweet",
                'description': "Authentic Chenna Poda (burnt cheese cake) - Odisha's signature sweet. Freshly made.",
                'category': categories['food'],
                'price': 350.00,
                'image_url': "https://example.com/chenna-poda.jpg",
                'stock_quantity': 30,
                'in_stock': True
            },
            {
                'product_id': "FOOD002",
                'merchant': merchants['odisha_foods'],
                'product_name': "Rasagulla - Fresh Pack",
                'description': "Fresh Odisha-style Rasagullas. Soft and spongy cottage cheese balls in light syrup.",
                'category': categories['food'],
                'price': 280.00, 
                'image_url': "https://example.com/rasagulla.jpg",
                'stock_quantity': 40,
                'in_stock': True
            },
            {
                'product_id': "FOOD003",
                'merchant': merchants['odisha_foods'],
                'product_name': "Organic Turmeric Powder",
                'description': "Pure organic turmeric powder from Kandhamal, Odisha. Known for its medicinal properties.",
                'category': categories['food'],
                'price': 450.00,
                'image_url': "https://example.com/kandhamal-turmeric.jpg",
                'stock_quantity': 50,
                'in_stock': True
            },

            # Stone carving products
            {
                'product_id': "STON001",
                'merchant': merchants['stone_carving'],
                'product_name': "Konark Wheel Replica - Stone Carving",
                'description': "Handcrafted replica of Konark Sun Temple's famous wheel. Made from black stone.",
                'category': categories['handicrafts'],
                'price': 5200.00,
                'image_url': "https://example.com/konark-wheel.jpg",
                'stock_quantity': 5,
                'in_stock': True
            },
            {
                'product_id': "STON002",
                'merchant': merchants['stone_carving'],
                'product_name': "Stone Elephant Sculpture",
                'description': "Beautiful stone elephant sculpture inspired by Odisha temple architecture.",
                'category': categories['handicrafts'], 
                'price': 3800.00,
                'image_url': "https://example.com/stone-elephant.jpg",
                'stock_quantity': 7,
                'in_stock': True
            }
        ]

        # Create or update products
        products_created = 0
        products_updated = 0
        
        for product_data in products_data:
            product_id = product_data['product_id']
            # Remove product_id from data since we're using it as lookup
            data_for_update = product_data.copy()
            del data_for_update['product_id']
            
            product, created = Product.objects.update_or_create(
                product_id=product_id,
                defaults=data_for_update
            )
            
            if created:
                products_created += 1
            else:
                products_updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully loaded Odisha sample data!\n'
                f'Merchants: {Merchant.objects.count()}, '
                f'Categories: {Category.objects.count()}, '
                f'Products: {Product.objects.count()} '
                f'({products_created} created, {products_updated} updated)'
            )
        )

        # Display sample data summary
        self.stdout.write("\n" + "="*50)
        self.stdout.write("ODISHA SAMPLE DATA SUMMARY")
        self.stdout.write("="*50)
        
        for merchant in Merchant.objects.all():
            self.stdout.write(
                f"Merchant: {merchant.business_name} "
                f"({merchant.merchant_id}) - "
                f"Products: {merchant.products.count()}"
            )