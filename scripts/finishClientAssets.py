"""Package retaken option stills as PDFs and encode the two Blender tours."""
from pathlib import Path
import json
import subprocess
import shutil
import fitz

root = Path(__file__).resolve().parents[1]
media = root / 'website/public/media'
downloads = root / 'website/public/downloads'
views = [('hero', 'Storefront', 'Storefront & service elevation'),
         ('service', 'Service', 'Service facade'), ('site', 'Site', 'Building & site')]

def createPdfs():
    for option in [1, 2]:
        palette = 'Forest green accent / light gray walls' if option == 1 else 'Light gray accent / forest green walls'
        for name, suffix, title in views:
            doc = fitz.open()
            page = doc.new_page(width=1190.55, height=841.89)
            ink = (.16, .21, .17); muted = (.40, .45, .39)
            page.insert_text((36, 46), 'SAGE', fontsize=25, fontname='hebo', color=ink)
            page.insert_text((36, 62), 'ENGINEERING & CONTRACTING', fontsize=8, color=muted)
            page.insert_text((220, 48), '672 Fuller Road', fontsize=25, color=ink)
            page.insert_text((220, 69), 'Ondrick | Chicopee, Massachusetts', fontsize=11, color=muted)
            page.insert_text((1030, 48), f'OPTION {option}', fontsize=12, fontname='hebo', color=ink)
            page.draw_line((36, 90), (1154, 90), color=(.83, .86, .81))
            page.insert_image(fitz.Rect(36, 108, 1154, 720), filename=str(root / f'output/clientOption{option}/{name}.png'), keep_proportion=True)
            page.insert_text((36, 755), title, fontsize=18, color=ink)
            page.insert_text((36, 775), palette + ' / white lower entrance walls', fontsize=11, color=muted)
            page.draw_line((36, 792), (1154, 792), color=(.83, .86, .81))
            page.insert_text((36, 813), '27 ft front canopy. Side canopy removed. Upper accent spans the full 45 ft 4 in entrance frontage.', fontsize=9, color=muted)
            page.insert_text((36, 828), 'Architectural visualization. Finish colors, planting and site layout are illustrative.', fontsize=8, color=muted)
            doc.set_metadata({'title': f'Ondrick - Option {option} - {title}', 'author': 'Sage Engineering & Contracting, Inc.'})
            target = downloads / f'clientOption{option}{suffix}.pdf'
            doc.save(target, deflate=True)
            preview = root / f'output/clientOption{option}/{suffix}Pdf.png'
            page.get_pixmap(matrix=fitz.Matrix(1, 1)).save(preview)
            doc.close()
            print(target.name, flush=True)

def encodeTours():
    for option in [1, 2]:
        frames = root / f'output/clientOption{option}/fastTourFrames'
        assert len(list(frames.glob('*.png'))) == 120, f'Option {option} frames incomplete'
        # Preserve the existing user-supplied music track; replace every picture frame.
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-i', str(frames / '%04d.png'),
            '-i', str(media / 'tour.mp4'), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264',
            '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-t', '10',
            '-movflags', '+faststart', str(media / f'option{option}/tour.mp4')], check=True)
        print(f'Option {option}: encoded ten-second preview with original music', flush=True)

def publishDefaults():
    # Existing direct links now resolve to the rebuilt option 1 assets too.
    for name in ['hero.webp', 'service.webp', 'site.webp', 'ondrick.glb', 'interiorNavigation.json', 'tour.mp4']:
        shutil.copy2(media / 'option1' / name, media / name)
    shutil.copy2(root / 'output/clientOption1/interiorUnit1.png', media / 'interiorUnit1.png')
    for suffix, legacy in [('.blend', 'ondrick-672-fuller.blend'), ('Storefront.pdf', 'ondrick-storefront.pdf'),
                           ('Service.pdf', 'ondrick-service-facade.pdf'), ('Site.pdf', 'ondrick-building-site.pdf')]:
        shutil.copy2(downloads / f'clientOption1{suffix}', downloads / legacy)
    # Preserve Blender's earlier backups outside the served public directory.
    archive = root / 'output/clientOptionBackups'
    archive.mkdir(exist_ok=True)
    for backup in downloads.glob('clientOption*.blend[0-9]'):
        target = archive / (backup.name + '.' + str(backup.stat().st_mtime_ns))
        shutil.move(str(backup), str(target))

if __name__ == '__main__':
    import sys
    if '--pdfs' in sys.argv: createPdfs()
    elif '--tours' in sys.argv: encodeTours(); publishDefaults()
    else: createPdfs(); encodeTours(); publishDefaults()
