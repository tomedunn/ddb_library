from .content import *
from bs4 import BeautifulSoup
import re

class Table(Content):
    def __init__(self, **kwargs):
        self.id = kwargs.get('id', None)
        self.name = kwargs.get('name', None)
        self.book_path = kwargs.get('book_path', None)
        self.url = kwargs.get('url', None)
        self.head = kwargs.get('head', None)
        self.body = kwargs.get('body', None)
        self.body_tags = kwargs.get('body_tags', None)
        self.html = kwargs.get('html', None)
        if self.html: self.__process_html__()

    def __process_html__(self):
        """Converts a HTML table block to a dictionary.
        """
        soup = BeautifulSoup(self.html, 'html.parser')

        tab = soup.find('caption')
        if tab:
            self.name = tab.get_text(strip=True)
            tab = tab.find(['h1','h2','h3','h4','h5'])
            if tab:
                self.id = tab.get('id', None)
        if self.url and self.id:
            self.url = self.url.split('#')[0] + '#' + self.id

        self.head = []
        thead = soup.find('thead')
        if thead:
            for tr in thead.find_all('tr'):
                row = [th.get_text().strip() for th in tr.find_all('th')]
                self.head += [row]

        self.body = []
        for tr in soup.find('tbody').find_all('tr'):
            row = [td.get_text().strip() for td in tr.find_all(['th','td'])]
            self.body += [row]

        self.body_tags = []
        for tr in soup.find('tbody').find_all('tr'):
            row = [td.name for td in tr.find_all(['th','td'])]
            self.body_tags += [row]
    
    def __repr__(self):
        return f'{self.to_dict()}'

    def to_dict(self):
        return {
            'content_type': 'Table',
            'id': self.id,
            'name': self.name,
            'book_path': self.book_path,
            'url': self.url,
            'head': self.head,
            'body': self.body,
            'body_tags': self.body_tags,
        }

    def to_markdown(self, **kwargs):
        """
        Converts the table to a markdown formatted string.
        
        Parameters
        ----------
        header : str
            The type of header to use for the table name, if present.
            Default value ``'h3'``.
        
        Returns
        -------
        text : str
            Markdown table.
        """
        header = kwargs.get('header', 'h3')

        pt = []
        
        # name
        if self.name: 
            hd = int(header[1]) * '#'
            if self.url:
                pt.append(f'{hd} [{self.name}]({self.url})')
            else:
                pt.append(f'{hd} {self.name}')

        if self.head:
            pt.append('| ' + ' | '.join(self.head[0]) + ' |')
            pt.append('|' + '|'.join([':-----' for h in self.head[0]]) + '|')

        for row, tags in zip(self.body, self.body_tags):
            pt.append('| ' + ' | '.join([f'**{r}**' if t == 'th' else r for r, t in zip(row,tags)]) + ' |')

        return '\n'.join(pt)
    
    def to_str(self):
        """
        Converts the table to a plain text string.
        
        Returns
        -------
        text : str
            Plain text table.
        """
        pt = []
        
        # name
        if self.name: pt.append(self.name)

        if self.head:
            pt.append('| ' + ' | '.join(self.head[0]) + ' |')
            pt.append('|' + '|'.join(['------' for h in self.head[0]]) + '|')

        for row in self.body:
            pt.append('| ' + ' | '.join(row) + ' |')

        return '\n'.join(pt)
