from .content import *
from .components import *
from .feature import Feature
from .figure import Figure
from .list import List
from .option import Option
from .paragraph import Paragraph
from .table import Table
from bs4 import BeautifulSoup
import re

class Item(Content):
    def __init__(self, **kwargs):
        self.id = kwargs.get('id', None)
        self.name = kwargs.get('name', None)
        self.book_path = kwargs.get('book_path', None)
        self.url = kwargs.get('url', None)
        
        self.description = kwargs.get('description', [])
        self.__process_description__()
        
        self.figure = kwargs.get('figure', None)
        if type(self.figure) is dict: self.figure = Figure(**self.figure)

        self.html = kwargs.get('html', None)
        if self.html: self.__process_html__()

    def __process_description__(self):
        for d in self.description:
            if type(d) is str:
                d = Paragraph(text=d)
            elif type(d) is dict:
                if d['content_type'] == 'Feature':
                    d = Feature(**d)
                elif d['content_type'] == 'List':
                    d = List(**d)
                elif d['content_type'] == 'Option':
                    d = Option(**d)
                elif d['content_type'] == 'Paragraph':
                    d = Paragraph(**d)
                elif d['content_type'] == 'Table':
                    d = Table(**d)

    def __process_html__(self, **kwargs):
        debugging = kwargs.get('debugging', False)
        
        soup = BeautifulSoup(self.html, 'html.parser')
        
        # name
        tag = soup.find(['h1','h2','h3','h4','h5'])
        a = tag.find('a', {'class': 'item-tooltip'})
        self.id = a['href'][11:]
        self.name = tag.get_text().strip()
        if self.url:
            self.url = self.url.split('#')[0] + '#' + tag['id']

        # description
        description = []
        s = tag.next_sibling
        for tag in s.find_next_siblings(['p','ol','ul','table']):
            if tag.name in ['p']:
                ptype = line_type(tag)
                if ptype == 'description':
                    description.append(Paragraph(text=tag.get_text().strip()))

                elif ptype == 'feature':
                    m = RE_FEATURE.match(tag.get_text().strip())
                    if not m: print(tag.get_text())
                    description.append(Feature(name=m['full_name'], description=[Paragraph(text=m['description'])]))

                elif ptype == 'option':
                    m = RE_FEATURE.match(tag.get_text().strip())
                    if not m: print(tag.get_text())
                    description.append(Option(name=m['full_name'], description=[Paragraph(text=m['description'])]))
            
            elif tag.name in ['ol','ul']:
                description.append(List(**{
                    'content_type': 'List',
                    'book_path': self.book_path,
                    'url': self.url,
                    'html': str(tag),
                }))
            elif tag.name == 'table':
                description.append(Table(**{
                    'content_type': 'Table',
                    'book_path': self.book_path,
                    'url': self.url,
                    'html': str(tag),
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
            'content_type': 'Item',
            'id': self.id,
            'name': self.name,
            'book_path': self.book_path,
            'url': self.url,
            'description': [d if type(d) is str else d.to_dict() for d in self.description],
            'figure': self.figure.to_dict() if self.figure else None,
        }

    def to_markdown(self, rules='2024', header='h3', br='  '):
        """
        Converts the item to a markdown string.

        Parameters
        ----------
        br : str
            The line break method used to separate lines. Any string can be used, but typically either ``'  '`` or ``'\n'``.
            Default value ``'  '``.
        
        header : str
            The base header used for the item. 
            Default value ``'h3'``.
        
        rules : str
            Determines how the item is formatted, either ``'2014'`` or ``'2024'``. 
            If ``'2014'`` the item will be formatted to match monsters published under the 2014 rules (5e), 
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

        # description
        for line in self.description:
            if type(line) is List:
                pt.append(line.to_markdown())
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

        # description
        for line in self.description:
            if type(line) is str:
                pt.append(line)
            elif type(line) is List:
                pt.append(line.to_str())
            elif type(line) is Table:
                pt.append('\n' + line.to_str() + '\n')
            else:
                pt.append(line.to_str(rules=rules) + '\n')

        return '\n'.join(pt)