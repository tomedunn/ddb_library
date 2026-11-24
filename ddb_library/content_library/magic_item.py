from .content import *
from .components import *
from .blockquote import Blockquote
from .figure import Figure
from .feature import Feature
from .list import List
from .monster import Monster
from .option import Option
from .paragraph import Paragraph
from .table import Table
from bs4 import BeautifulSoup
import re

class MagicItem(Content):
    def __init__(self, **kwargs):
        self.id = kwargs.get('id', None)
        self.name = kwargs.get('name', None)
        self.book_path = kwargs.get('book_path', None)
        self.url = kwargs.get('url', None)
        
        self.type = kwargs.get('type', None)
        self.subtype = kwargs.get('subtype', None)
        self.rarity = kwargs.get('rarity', None)
        self.attunement = kwargs.get('attunement', None)

        self.description = kwargs.get('description', [])
        self.__process_description__()

        self.figure = kwargs.get('figure', None)
        if type(self.figure) is dict: self.figure = Figure(**self.figure)

        self.html = kwargs.get('html', None)
        if self.html: self.__process_html__(**kwargs)

    def __process_description__(self):
        for d in self.description:
            if type(d) is str:
                d = Paragraph(text=d)
            elif type(d) is dict:
                if d['content_type'] == 'Blockquote':
                    d = Blockquote(**d)
                elif d['content_type'] == 'Feature':
                    d = Feature(**d)
                elif d['content_type'] == 'List':
                    d = List(**d)
                elif d['content_type'] == 'Monster':
                    d = Monster(**d)
                elif d['content_type'] == 'Option':
                    d = Option(**d)
                elif d['content_type'] == 'Paragraph':
                    d = Paragraph(**d)
                elif d['content_type'] == 'Table':
                    d = Table(**d)

    def __process_html__(self, **kwargs):
        debugging = kwargs.get('debugging', False)
        
        soup = BeautifulSoup(self.html.replace('\n',''), 'html.parser')

        # header
        s = soup.find(['h2','h3','h4','h5'])
        if self.url:
            self.url = self.url.split('#')[0] + '#' + s['id']
        
        tag = soup.contents[0]
        a = tag.find('a', {'class': 'tooltip-hover magic-item-tooltip'})
        if a:
            self.id = a['href'].split('/')[-1]
            self.name = a.get_text('', strip=True)
        tag = tag.next_sibling

        # skip figure for now
        if tag.name in ['figure']:
            tag = tag.next_sibling
        
        # meta data
        m = re.match(
            r'\b(?P<type>armor|potion|ring|rod|scroll|staff|wand|weapon|wondrous item)\b\s*'
            r'(?:\((?P<subtype>[^\)]+)\))?,\s*'
            r'\b(?P<rarity>common|uncommon|rare|very rare|legendary|artifact|rarity [\w\s]+|varies)\b\s*'
            r'(?:\((?P<attunement>requires attunement)\))?',
            tag.get_text('', strip=True),
            re.IGNORECASE
        )
        if m:
            self.type = m['type']
            self.subtype = m.group('subtype')
            self.rarity = m['rarity']
            self.attunement = m.group('attunement')

        # description
        description = []
        for e in tag.find_next_siblings(['blockquote','div','ol','p','ul','table']):
            if e.name == 'p':
                p_type = line_type(e)
                if p_type == 'description':
                    description.append(Paragraph(text=e.get_text().strip()))
                
                elif p_type == 'feature':
                    m = RE_FEATURE.match(e.get_text().strip())
                    if not m and debugging: print(tag.get_text())
                    description.append(Feature(name=m['full_name'], description=[Paragraph(text=m['description'])]))
                
                elif p_type == 'option':
                    m = RE_FEATURE.match(e.get_text().strip())
                    if not m and debugging: print(tag.get_text())
                    description.append(Option(name=m['full_name'], description=[Paragraph(text=m['description'])]))
                
                else:
                    # these are mostly text, but maybe there are some exceptions
                    description.append(Paragraph(text=e.get_text().strip()))

            elif e.name == 'blockquote':
                description.append(Blockquote(**{
                    'content_type': 'Blockquote',
                    'book_path': self.book_path,
                    'url': self.url,
                    'html': str(e),
                    'debugging': debugging,
                }))
            elif e.name == 'div':
                description.append(Monster(**{
                    'content_type': 'Monster',
                    'book_path': self.book_path,
                    'url': self.url,
                    'html': str(e),
                }))
            elif e.name in ['ol','ul']:
                description.append(List(**{
                    'content_type': 'List',
                    'book_path': self.book_path,
                    'url': self.url,
                    'html': str(e),
                }))
            elif e.name == 'table':
                description.append(Table(**{
                    'content_type': 'Table',
                    'book_path': self.book_path,
                    'url': self.url,
                    'html': str(e),
                }))
        
        self.description = description

        # figure
        figure = Figure(
            book_path=self.book_path,
            url=self.url,
            html=self.html.replace('\n',''),
        )
        if figure.src: self.figure = figure
    
    def __repr__(self):
        return f'{self.to_dict()}'

    def to_dict(self):
        return {
            'content_type': 'Magic Item',
            'id': self.id,
            'name': self.name,
            'book_path': self.book_path,
            'url': self.url,
            'type': self.type,
            'subtype': self.subtype,
            'rarity': self.rarity,
            'attunement': self.attunement,
            'description': [d if type(d) is str else d.to_dict() for d in self.description],
            'figure': self.figure.to_dict() if self.figure else None,
        }

    def to_markdown(self, rules='2024', header='h3', br='  '):
        """
        Converts the magic item to a markdown string.

        Parameters
        ----------
        br : str
            The line break method used to separate lines. Any string can be used, but typically either ``'  '`` or ``'\n'``.
            Default value ``'  '``.
        
        header : str
            The base header used for the magic item. 
            Default value ``'h3'``.
        
        rules : str
            Determines how the magic item is formatted, either ``'2014'`` or ``'2024'``. 
            If ``'2014'`` the magic item will be formatted to match monsters published under the 2014 rules (5e), 
            and if ``'2024'`` the format will match those published under the 2024 rules (5.5e).
            Default value ``'2024'``.
        
        Returns
        -------
        text : str
            Markdown monster stat block.
        """
        pt = []
        
        # name
        hd = int(header[1]) * '#'
        if self.url:
            pt.append(f'{hd} [{self.name}]({self.url})')
        else:
            pt.append(f'{hd} {self.name}')

        # meta
        if self.type:
            meta = f'{self.type}'
            if self.subtype: meta += f' ({self.subtype})'
            meta += f', {self.rarity}'
            pt.append(f'_{meta}_' + br)

        # description
        for line in self.description:
            if type(line) is List:
                pt.append(line.to_markdown())
            elif type(line) is Monster:
                pt.append('\n' + line.to_markdown(rules=rules, br=br, header=f'h{int(header[1])+1}',) + '\n')
            elif type(line) is Table:
                pt.append('\n' + line.to_markdown(header=f'h{int(header[1])+1}') + '\n')
            else:
                pt.append(line.to_markdown(rules=rules, header=f'h{int(header[1])+1}', br=br) + '\n')

        if self.figure:
            pt.append(self.figure.to_markdown() + '\n')
        
        return '\n'.join(pt)

    def to_str(self, rules='2024'):
        """
        Converts the magic item to a plain text string.

        Parameters
        ----------
        rules : str
            Determines how the magic item is formatted, either ``'2014'`` or ``'2024'``. 
            If ``'2014'`` the stat block will be formatted to match magic items published under the 2014 rules (5e), 
            and if ``'2024'`` the format will match those published under the 2024 rules (5.5e).
            Default value ``'2024'``.
        
        Returns
        -------
        text : str
            Plain text magic item.
        """
        pt = []
        
        # name
        pt.append(self.name)

        # meta
        if self.type:
            meta = f'{self.type}'
            if self.subtype: meta += f' ({self.subtype})'
            meta += f', {self.rarity}'
            pt.append(meta)

        # description
        for line in self.description:
            if type(line) is str:
                pt.append(line)
            elif type(line) is List:
                pt.append(line.to_str())
            elif type(line) is Monster:
                pt.append('\n' + line.to_str() + '\n')
            elif type(line) is Table:
                pt.append('\n' + line.to_str() + '\n')
            else:
                pt.append(line.to_str(rules=rules) + '\n')

        return '\n'.join(pt)
