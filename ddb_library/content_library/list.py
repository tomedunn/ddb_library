from .content import *
from .components import *
from .option import Option
from .paragraph import Paragraph
from bs4 import BeautifulSoup
import re

class List(Content):
    def __init__(self, **kwargs):
        self.book_path = kwargs.get('book_path', None)
        self.url = kwargs.get('url', None)
        self.list_type = kwargs.get('list_type', None)
        self.list_items = kwargs.get('list_items', [])
        self.html = kwargs.get('html', None)
        if self.html: self.__process_html__()

    def __process_html__(self):
        """
        Extracts parameters from html.
        """
        soup = BeautifulSoup(self.html, 'html.parser')

        tag = soup.contents[0]
        self.list_type = 'ordered' if tag.name == 'ol' else 'unordered'

        self.list_items = []
        for li in tag.find_all('li'):
            if li.contents[0].name == 'strong':
                m = RE_FEATURE.match(li.get_text())
                if not m: print(li.get_text())
                self.list_items.append(Option(name=m['full_name'], description=[Paragraph(text=m['description'])]))
            else:
                self.list_items.append(Paragraph(text=li.get_text().strip()))
    
    def __repr__(self):
        return f'{self.to_dict()}'

    def process_list_items(self):
        for d in self.list_items:
            if type(d) is str:
                d = Paragraph(text=d)
            elif type(d) is dict:
                if d['content_type'] == 'Option':
                    d = Option(**d)
                elif d['content_type'] == 'Paragraph':
                    d = Paragraph(**d)

    def to_dict(self):
        return {
            'content_type': 'List',
            'book_path': self.book_path,
            'url': self.url,
            'list_type': self.list_type,
            'list_items': [x.to_dict() for x in self.list_items],
        }

    def to_markdown(self, **kwargs):
        """
        Converts the list to a markdown formatted string.
        
        Returns
        -------
        text : str
            Markdown list.
        """
        pt = []
        
        i = 0
        for li in self.list_items:
            i += 1
            prefix = f' {i}.' if self.list_type == 'ordered' else ' *'
            pt.append(f'{prefix} {li.to_markdown()}')

        return '\n'.join(pt)
    
    def to_str(self):
        """
        Converts the list to a plain text string.
        
        Returns
        -------
        text : str
            Plain text list.
        """
        pt = []

        i = 0
        for li in self.list_items:
            i += 1
            prefix = f' {i}.' if self.list_type == 'ordered' else ' *'
            pt.append(f'{prefix} {li.to_str()}')

        return '\n'.join(pt)
