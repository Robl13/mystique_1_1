#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from bs4 import BeautifulSoup
import re
import os
import unicodedata

def slugify(text):
    """Convert text to safe folder/file name"""
    # Normalize unicode characters
    text = unicodedata.normalize('NFKD', text)
    # Remove special characters, keep only alphanumeric and spaces
    text = re.sub(r'[^\w\s-]', '', text).strip()
    # Replace spaces with underscores
    text = re.sub(r'[-\s]+', '_', text)
    return text

def parse_html_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        html_content = f.read()

    soup = BeautifulSoup(html_content, 'html.parser')
    services = []

    # Find all service categories
    categories = soup.find_all('li', class_='purify_0ZSpDvECV9G0vejvK39DXw==')

    for category_elem in categories:
        # Get category name
        category_header = category_elem.find('h3', class_='purify_MMJvjXIQs7HZHKP-vzXBQg==')
        if not category_header:
            continue
        category_name = category_header.get_text(strip=True)

        # Find all services in this category
        service_items = category_elem.find_all('li', attrs={'data-testid': 'service'})

        for service_item in service_items:
            service = {'category': category_name}

            # Get service name
            name_elem = service_item.find('h4', attrs={'data-testid': 'service-name'})
            if name_elem:
                service['name'] = name_elem.get_text(strip=True)

            # Get price
            price_elem = service_item.find('div', attrs={'data-testid': 'service-price'})
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                price_text = price_text.replace('\xa0', ' ')
                service['price'] = price_text
            else:
                service['price'] = 'Brak ceny'

            # Get duration
            duration_elem = service_item.find('span', attrs={'data-testid': 'service-duration'})
            if duration_elem:
                duration_text = duration_elem.get_text(strip=True)
                service['duration'] = duration_text
            else:
                service['duration'] = 'Brak czasu'

            # Get description
            desc_container = service_item.find('span', class_=lambda x: x and 'purify_PcZ-PTcea35hRAPF9wXjOA==' in x)
            if desc_container:
                desc_text = desc_container.get_text(separator=' ', strip=True)
                desc_text = re.sub(r'\s+', ' ', desc_text)
                if desc_text and len(desc_text) > 5:
                    service['description'] = desc_text
                else:
                    service['description'] = ''
            else:
                service['description'] = ''

            # Get variant/notes
            variant_elem = service_item.find('div', class_='purify_lOFMtRE8fVOt5EjzSF6leQ==')
            if variant_elem:
                variant_text = variant_elem.get_text(strip=True)
                service['notes'] = variant_text if variant_text else ''
            else:
                service['notes'] = ''

            services.append(service)

    return services

def create_folder_structure(services, base_folder):
    """Create folder structure with categories and service files"""

    # Create base folder
    os.makedirs(base_folder, exist_ok=True)

    # Group services by category
    categories = {}
    for service in services:
        category = service['category']
        if category not in categories:
            categories[category] = []
        categories[category].append(service)

    stats = {
        'categories': 0,
        'services': 0,
        'folders_created': []
    }

    # Create folders and files for each category
    for category_name, category_services in categories.items():
        # Create category folder
        category_folder_name = slugify(category_name)
        category_path = os.path.join(base_folder, category_folder_name)
        os.makedirs(category_path, exist_ok=True)
        stats['folders_created'].append(category_folder_name)
        stats['categories'] += 1

        # Create a summary file for the category
        summary_path = os.path.join(category_path, '_KATEGORIA.md')
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(f"# {category_name}\n\n")
            f.write(f"**Liczba usług:** {len(category_services)}\n\n")
            f.write("---\n\n")
            f.write("## Lista usług w tej kategorii:\n\n")
            for idx, service in enumerate(category_services, 1):
                f.write(f"{idx}. **{service['name']}** - {service['price']}\n")

        # Create individual service files
        for idx, service in enumerate(category_services, 1):
            service_name = service['name']
            service_file_name = slugify(service_name)

            # Limit filename length
            if len(service_file_name) > 100:
                service_file_name = service_file_name[:100]

            service_file_name = f"{idx:02d}_{service_file_name}.md"
            service_path = os.path.join(category_path, service_file_name)

            # Write service details to file
            with open(service_path, 'w', encoding='utf-8') as f:
                f.write(f"# {service_name}\n\n")
                f.write(f"**Kategoria:** {category_name}\n\n")
                f.write("---\n\n")
                f.write("## Szczegóły\n\n")
                f.write(f"- **💰 Cena:** {service['price']}\n")
                f.write(f"- **⏱️ Czas trwania:** {service['duration']}\n")

                if service.get('notes'):
                    f.write(f"- **📌 Uwagi:** {service['notes']}\n")

                if service.get('description'):
                    f.write(f"\n## 📝 Opis\n\n")
                    # Format description with word wrapping
                    desc = service['description']
                    words = desc.split()
                    lines = []
                    current_line = []
                    current_length = 0
                    max_width = 100

                    for word in words:
                        if current_length + len(word) + 1 <= max_width:
                            current_line.append(word)
                            current_length += len(word) + 1
                        else:
                            if current_line:
                                lines.append(' '.join(current_line))
                            current_line = [word]
                            current_length = len(word)

                    if current_line:
                        lines.append(' '.join(current_line))

                    f.write('\n'.join(lines))
                    f.write("\n")

                f.write(f"\n---\n\n")
                f.write(f"*Źródło: Mystique by Magda - Poznań*\n")

            stats['services'] += 1

    return stats

if __name__ == '__main__':
    html_file = '/Users/andriy/0_projekts/mystique_1_1/Mystique by Magda - Instytut Naturalnego Piękna - Poznań - Zarezerwuj Wizytę Online - Ceny, opinie, zdjęcia.html'
    base_folder = '/Users/andriy/0_projekts/mystique_1_1/uslugi'

    print("📊 Rozpoczynam ekstrakcję danych z HTML...")
    services = parse_html_file(html_file)
    print(f"✅ Znaleziono {len(services)} usług\n")

    print(f"📁 Tworzę strukturę folderów w: {base_folder}")
    stats = create_folder_structure(services, base_folder)

    print(f"\n{'='*80}")
    print("✅ STRUKTURA FOLDERÓW UTWORZONA!")
    print(f"{'='*80}")
    print(f"\n📊 Statystyki:")
    print(f"   - Utworzono folderów kategorii: {stats['categories']}")
    print(f"   - Utworzono plików usług: {stats['services']}")
    print(f"\n📁 Lokalizacja: {base_folder}")
    print(f"\n📂 Utworzone foldery kategorii:")
    for folder in stats['folders_created']:
        print(f"   ✓ {folder}/")

    print(f"\n{'='*80}")
    print("🎉 Gotowe! Każda kategoria ma własny folder z plikami usług.")
    print(f"{'='*80}\n")
