#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from bs4 import BeautifulSoup
import re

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
                # Clean up price
                price_text = price_text.replace('\xa0', ' ').replace('zł', '').strip()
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
                # Get all text, clean up
                desc_text = desc_container.get_text(separator=' ', strip=True)
                # Remove excessive whitespace
                desc_text = re.sub(r'\s+', ' ', desc_text)
                if desc_text and len(desc_text) > 5:  # Only if meaningful description
                    service['description'] = desc_text
                else:
                    service['description'] = ''
            else:
                service['description'] = ''

            # Get variant info (if any)
            variant_elem = service_item.find('div', class_='purify_lOFMtRE8fVOt5EjzSF6leQ==')
            if variant_elem:
                variant_text = variant_elem.get_text(strip=True)
                if variant_text and 'Wariant' in variant_text:
                    service['variant'] = variant_text
                elif variant_text:
                    service['note'] = variant_text

            services.append(service)

    return services

def print_detailed_table(services):
    """Print detailed services table"""
    print("\n" + "="*140)
    print(" "*50 + "PEŁNA LISTA USŁUG - MYSTIQUE BY MAGDA")
    print("="*140)

    current_category = None
    for idx, service in enumerate(services, 1):
        category = service.get('category', 'Brak kategorii')

        # Print category header when it changes
        if category != current_category:
            current_category = category
            print(f"\n{'╔'+'═'*138+'╗'}")
            print(f"║ KATEGORIA: {category:<126}║")
            print(f"{'╚'+'═'*138+'╝'}")

        # Print service details
        name = service.get('name', 'Brak nazwy')
        price = service.get('price', 'Brak ceny')
        duration = service.get('duration', 'Brak czasu')
        description = service.get('description', '')
        variant = service.get('variant', '')
        note = service.get('note', '')

        print(f"\n┌─ USŁUGA #{idx}: {name}")
        print(f"│  💰 Cena: {price} zł")
        print(f"│  ⏱  Czas: {duration}")

        if variant:
            print(f"│  🔖 {variant}")
        if note:
            print(f"│  📌 {note}")

        if description and len(description) > 0:
            # Word wrap description
            max_width = 130
            words = description.split()
            lines = []
            current_line = []
            current_length = 0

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

            if lines:
                print(f"│  📝 Opis:")
                for line in lines:
                    print(f"│     {line}")

        print("└" + "─"*138)

    print(f"\n{'='*140}")
    print(f"PODSUMOWANIE: Znaleziono {len(services)} usług w {len(set(s['category'] for s in services))} kategoriach")
    print(f"{'='*140}\n")

if __name__ == '__main__':
    html_file = '/Users/andriy/0_projekts/mystique_1_1/Mystique by Magda - Instytut Naturalnego Piękna - Poznań - Zarezerwuj Wizytę Online - Ceny, opinie, zdjęcia.html'

    services = parse_html_file(html_file)
    print_detailed_table(services)
