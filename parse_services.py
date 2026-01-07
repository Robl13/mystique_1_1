#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from html.parser import HTMLParser
import re

class BooksyServicesParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.services = []
        self.current_category = None
        self.current_service = {}
        self.in_category_header = False
        self.in_service_name = False
        self.in_service_price = False
        self.in_service_duration = False
        self.in_service_description = False
        self.description_buffer = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)

        # Detect category headers
        if tag == 'h3' and 'class' in attrs_dict:
            if 'purify_MMJvjXIQs7HZHKP-vzXBQg==' in attrs_dict['class']:
                self.in_category_header = True

        # Detect service names
        if tag == 'h4' and attrs_dict.get('data-testid') == 'service-name':
            self.in_service_name = True
            self.current_service = {'category': self.current_category}

        # Detect service prices
        if tag == 'div' and attrs_dict.get('data-testid') == 'service-price':
            self.in_service_price = True

        # Detect service duration
        if tag == 'span' and attrs_dict.get('data-testid') == 'service-duration':
            self.in_service_duration = True

        # Detect service description
        if self.in_service_name and tag == 'span' and 'purify_PcZ-PTcea35hRAPF9wXjOA==' in attrs_dict.get('class', ''):
            self.in_service_description = True

        if self.in_service_description and tag in ['p', 'strong', 'em', 'br']:
            if tag == 'br':
                self.description_buffer.append('\n')

    def handle_data(self, data):
        data = data.strip()
        if not data:
            return

        if self.in_category_header:
            self.current_category = data
            self.in_category_header = False

        elif self.in_service_name:
            self.current_service['name'] = data
            self.in_service_name = False

        elif self.in_service_price:
            # Clean up price data
            price = data.replace('\xa0', ' ').replace('zł', '').strip()
            self.current_service['price'] = price
            self.in_service_price = False

        elif self.in_service_duration:
            # Clean up duration data
            duration = data.strip()
            self.current_service['duration'] = duration
            self.in_service_duration = False

        elif self.in_service_description:
            self.description_buffer.append(data)

    def handle_endtag(self, tag):
        # End of service description
        if tag == 'span' and self.in_service_description:
            self.in_service_description = False
            if self.description_buffer:
                desc = ' '.join(self.description_buffer).strip()
                self.current_service['description'] = desc
                self.description_buffer = []

        # Service completed when we see </div> after collecting service data
        if tag == 'li' and self.current_service.get('name'):
            self.services.append(self.current_service.copy())
            self.current_service = {}

def parse_html_file(filename):
    parser = BooksyServicesParser()

    with open(filename, 'r', encoding='utf-8') as f:
        html_content = f.read()
        parser.feed(html_content)

    return parser.services

def print_services_table(services):
    """Print services in a formatted table"""
    print("\n" + "="*120)
    print("WSZYSTKIE USŁUGI - Mystique by Magda")
    print("="*120)

    current_category = None
    for idx, service in enumerate(services, 1):
        category = service.get('category', 'Brak kategorii')

        # Print category header when it changes
        if category != current_category:
            current_category = category
            print(f"\n{'─'*120}")
            print(f"KATEGORIA: {category}")
            print(f"{'─'*120}")

        # Print service details
        name = service.get('name', 'Brak nazwy')
        price = service.get('price', 'Brak ceny')
        duration = service.get('duration', 'Brak czasu')
        description = service.get('description', '')

        print(f"\n{idx}. {name}")
        print(f"   Cena: {price}")
        print(f"   Czas trwania: {duration}")
        if description and len(description) > 0:
            # Truncate long descriptions
            if len(description) > 150:
                description = description[:150] + "..."
            print(f"   Opis: {description}")

    print(f"\n{'='*120}")
    print(f"PODSUMOWANIE: Znaleziono {len(services)} usług")
    print(f"{'='*120}\n")

if __name__ == '__main__':
    html_file = '/Users/andriy/0_projekts/mystique_1_1/Mystique by Magda - Instytut Naturalnego Piękna - Poznań - Zarezerwuj Wizytę Online - Ceny, opinie, zdjęcia.html'

    services = parse_html_file(html_file)
    print_services_table(services)
