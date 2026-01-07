#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from bs4 import BeautifulSoup
import re
import csv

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
                # Clean up price - remove non-breaking spaces, "zł", "+"
                price_text = price_text.replace('\xa0', '').replace('zł', '').replace('+', '').strip()
                service['price'] = price_text
            else:
                service['price'] = ''

            # Get duration
            duration_elem = service_item.find('span', attrs={'data-testid': 'service-duration'})
            if duration_elem:
                duration_text = duration_elem.get_text(strip=True)
                service['duration'] = duration_text
            else:
                service['duration'] = ''

            # Get description
            desc_container = service_item.find('span', class_=lambda x: x and 'purify_PcZ-PTcea35hRAPF9wXjOA==' in x)
            if desc_container:
                # Get all text, clean up
                desc_text = desc_container.get_text(separator=' ', strip=True)
                # Remove excessive whitespace
                desc_text = re.sub(r'\s+', ' ', desc_text)
                if desc_text and len(desc_text) > 5:
                    service['description'] = desc_text
                else:
                    service['description'] = ''
            else:
                service['description'] = ''

            # Get variant info (if any)
            variant_elem = service_item.find('div', class_='purify_lOFMtRE8fVOt5EjzSF6leQ==')
            if variant_elem:
                variant_text = variant_elem.get_text(strip=True)
                if variant_text:
                    service['notes'] = variant_text
                else:
                    service['notes'] = ''
            else:
                service['notes'] = ''

            services.append(service)

    return services

def export_to_csv(services, output_file):
    """Export services to CSV file"""

    # Define CSV columns
    fieldnames = ['ID', 'Kategoria', 'Nazwa usługi', 'Cena (PLN)', 'Czas trwania', 'Opis', 'Uwagi']

    with open(output_file, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        # Write header
        writer.writeheader()

        # Write data
        for idx, service in enumerate(services, 1):
            writer.writerow({
                'ID': idx,
                'Kategoria': service.get('category', ''),
                'Nazwa usługi': service.get('name', ''),
                'Cena (PLN)': service.get('price', ''),
                'Czas trwania': service.get('duration', ''),
                'Opis': service.get('description', ''),
                'Uwagi': service.get('notes', '')
            })

    return len(services)

if __name__ == '__main__':
    html_file = '/Users/andriy/0_projekts/mystique_1_1/Mystique by Magda - Instytut Naturalnego Piękna - Poznań - Zarezerwuj Wizytę Online - Ceny, opinie, zdjęcia.html'
    output_csv = '/Users/andriy/0_projekts/mystique_1_1/mystique_uslugi.csv'

    print("📊 Rozpoczynam ekstrakcję danych z HTML...")
    services = parse_html_file(html_file)

    print(f"✅ Znaleziono {len(services)} usług w {len(set(s['category'] for s in services))} kategoriach")

    print(f"\n💾 Eksportuję do pliku CSV: {output_csv}")
    count = export_to_csv(services, output_csv)

    print(f"\n✅ SUKCES! Wyeksportowano {count} usług do pliku CSV")
    print(f"📁 Lokalizacja: {output_csv}")
    print(f"\n📝 Plik zawiera kolumny:")
    print("   1. ID - numer porządkowy")
    print("   2. Kategoria - kategoria usługi")
    print("   3. Nazwa usługi - pełna nazwa")
    print("   4. Cena (PLN) - cena bez 'zł'")
    print("   5. Czas trwania - czas w minutach/godzinach")
    print("   6. Opis - szczegółowy opis (jeśli dostępny)")
    print("   7. Uwagi - dodatkowe informacje, warianty")
    print(f"\n🎉 Plik gotowy do otwarcia w Excel, Google Sheets lub innym programie!")
