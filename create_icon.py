"""
SCADA Simulator için basit bir icon oluşturur
PIL/Pillow gerektirir: pip install pillow
"""

try:
    from PIL import Image, ImageDraw, ImageFont
    import os
    
    def create_icon():
        # 256x256 boyutunda ikon oluştur
        size = 256
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Arka plan - Koyu mavi gradyan efekti
        for i in range(size):
            alpha = int(255 * (1 - i / size))
            draw.ellipse([10, 10, size-10, size-10], 
                        fill=(26, 82, 118, 255),
                        outline=(74, 158, 255, alpha))
        
        # Kenarlık
        draw.ellipse([10, 10, size-10, size-10], 
                    outline=(74, 158, 255, 255), width=6)
        
        # İç çember
        draw.ellipse([60, 60, size-60, size-60], 
                    outline=(46, 204, 113, 255), width=4)
        
        # Merkez nokta
        center = size // 2
        draw.ellipse([center-15, center-15, center+15, center+15], 
                    fill=(46, 204, 113, 255))
        
        # "SCADA" metni için
        try:
            # Sistem fontunu kullanmaya çalış
            font = ImageFont.truetype("arial.ttf", 36)
        except:
            # Varsayılan font
            font = ImageFont.load_default()
        
        # Bağlantı çizgileri (RS485 simgesi)
        line_color = (74, 158, 255, 255)
        draw.line([center, 80, center, center-20], fill=line_color, width=4)
        draw.line([center, center+20, center, size-80], fill=line_color, width=4)
        draw.line([80, center, center-20, center], fill=line_color, width=4)
        draw.line([center+20, center, size-80, center], fill=line_color, width=4)
        
        # ICO dosyası olarak kaydet (Windows icon format)
        ico_sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
        img.save('scada_icon.ico', format='ICO', sizes=ico_sizes)
        
        # PNG olarak da kaydet (önizleme için)
        img.save('scada_icon.png', format='PNG')
        
        print("✓ Icon oluşturuldu:")
        print("  - scada_icon.ico (Windows için)")
        print("  - scada_icon.png (önizleme)")
        print("\nKullanım için SCADA_Simulator.spec dosyasında:")
        print("  icon='scada_icon.ico'")
        
    create_icon()
    
except ImportError:
    print("PIL/Pillow gerekli!")
    print("Kurulum: pip install pillow")
except Exception as e:
    print(f"Icon oluşturma hatası: {e}")

