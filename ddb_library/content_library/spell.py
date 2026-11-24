from .content import *
from .components import *
from .blockquote import Blockquote
from .feature import Feature
from .figure import Figure
from .list import List
from .monster import Monster
from .option import Option
from .paragraph import Paragraph
from .table import Table
from bs4 import BeautifulSoup
import re

class Spell(Content):
    def __init__(self, **kwargs):
        self.id = kwargs.get('id', None)
        self.name = kwargs.get('name', None)
        self.book_path = kwargs.get('book_path', None)
        self.url = kwargs.get('url', None)
        self.level = kwargs.get('level', None)
        self.school = kwargs.get('school', None)
        self.casting_time = kwargs.get('casting_time', None)
        self.range = kwargs.get('range', None)
        self.components = kwargs.get('components', None)
        self.duration = kwargs.get('duration', None)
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
        
        soup = BeautifulSoup(self.html, 'html.parser')
        
        # get spell name and id
        s = soup.find(['h3','h4','h5'])
        if self.url:
            self.url = self.url.split('#')[0] + '#' + s['id']
        
        a = s.find('a', {'class': 'tooltip-hover spell-tooltip'})
        self.id = a['href'][8:]
        self.name = a.get_text('', strip=False)
        spell = {
            'id': a['href'][8:],
            'name': a.get_text('', strip=False),
            'level': None,
            'school': None,
            'casting time': None,
            'range': None,
            'components': None,
            'duration': None,
            'description': []
        }
        
        # get spell header information
        s = s.find_next_sibling('p')
        RE_SCHOOL = re.compile(r'(abjuration|conjuration|divination|enchantment|evocation|illusion|necromancy|transmutation)', re.IGNORECASE)
        if m := RE_SCHOOL.search(s.get_text('', strip=False)):
            self.school = m.group()
    
        RE_LEVEL = re.compile(r'(cantrip|\d[^\s]+|level \d)', re.IGNORECASE)
        if m := RE_LEVEL.search(s.get_text('', strip=False)):
            self.level = m.group()
    
        RE_HEADER = re.compile(r'^(?P<name>casting time|range|components|duration)\s*:\s*(?P<value>.+)', re.IGNORECASE)
        while True:
            s = s.find_next_sibling('p')
            m = RE_HEADER.match(s.get_text('', strip=False))
            if m:
                spell[m.group('name').lower()] = m.group('value')
            else:
                break
        self.casting_time = spell.get('casting time', self.casting_time)
        self.range = spell.get('range', self.range)
        self.components = spell.get('components', self.components)
        self.duration = spell.get('duration', self.duration)
        
        # get remaining monster stats
        description = []
        s = s.find_previous_sibling()
        for e in s.find_next_siblings(['blockquote','div','p','ol','ul','table']):
            if e.name == 'p':
                ptype = line_type(e)
                if ptype == 'description':
                    description.append(Paragraph(text=e.get_text().strip()))

                elif ptype == 'feature':
                    m = RE_FEATURE.match(e.get_text().strip())
                    if not m and debugging: print(e.get_text())
                    description.append(Feature(name=m['full_name'], description=[Paragraph(text=m['description'])]))
                
                elif ptype == 'option':
                    m = RE_FEATURE.match(e.get_text().strip())
                    if not m and debugging: print(e.get_text())
                    description.append(Option(name=m['full_name'], description=[Paragraph(text=m['description'])]))

            elif e.name == 'blockquote':
                description.append(Blockquote(**{
                    'content_type': 'Blockquote',
                    'book_path': self.book_path,
                    'url': self.url,
                    'html': str(e),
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
            'content_type': 'Spell',
            'id': self.id,
            'name': self.name,
            'book_path': self.book_path,
            'url': self.url,
            'level': self.level,
            'school': self.school,
            'casting_time': self.casting_time,
            'range': self.range,
            'components': self.components,
            'duration': self.duration,
            'description': [d.to_dict() for d in self.description],
            'figure': self.figure.to_dict() if self.figure else None,
        }

    def to_markdown(self, **kwargs):
        """
        Converts the spell to a plain text string.

        Parameters
        ----------
        br : str
            The line break method used to separate lines. Any string can be used, but typically either ``'  '`` or ``'\n'``.
            Default value ``'  '``.
        
        header : str
            The type of header to use for the table name, if present.
            Default value ``'h3'``.
        
        rules : str
            Determines how the spell is formatted, either ``'2014'`` or ``'2024'``. 
            If ``'2014'`` the stat block will be formatted to match spells published under the 2014 rules (5e), 
            and if ``'2024'`` the format will match those published under the 2024 rules (5.5e).
            Default value ``'2024'``.
        
        Returns
        -------
        text : str
            Markdown spell.
        """
        br = kwargs.get('br', '  ')
        header = kwargs.get('header', 'h3')
        rules = kwargs.get('rules', '2024')
        
        pt = []
        
        # name
        hd = int(header[1]) * '#'
        if self.url:
            pt.append(f'{hd} [{self.name}]({self.url})')
        else:
            pt.append(f'{hd} {self.name}')

        # meta
        if self.level == 'Cantrip':
            pt.append(f'_{self.school} {self.level}_' + br)
        else:
            pt.append(f'_{self.level} {self.school}_' + br)

        pt.append(f'**Casting Time:** {self.casting_time}' + br)
        pt.append(f'**Range:** {self.range}' + br)
        pt.append(f'**Components:** {self.components}' + br)
        pt.append(f'**Duration:** {self.duration}' + br)
        pt.append('')

        # description
        for line in self.description:
            if type(line) in [Monster,Table]:
                pt.append('\n' + line.to_markdown(rules=rules, header=f'h{int(header[1])+1}', br=br) + '\n')
            #elif type(line) is List:
            #    pt.append(line.to_markdown())
            else:
                pt.append(line.to_markdown(rules=rules, header=f'h{int(header[1])+1}', br=br) + '\n')

        if self.figure:
            pt.append(self.figure.to_markdown() + '\n')
        
        return '\n'.join(pt)

    def to_str(self, rules='2024'):
        """
        Converts the spell to a plain text string.

        Parameters
        ----------
        rules : str
            Determines how the spell is formatted, either ``'2014'`` or ``'2024'``. 
            If ``'2014'`` the stat block will be formatted to match spells published under the 2014 rules (5e), 
            and if ``'2024'`` the format will match those published under the 2024 rules (5.5e).
            Default value ``'2024'``.
        
        Returns
        -------
        text : str
            Plain text spell.
        """
        pt = []
        
        # name
        pt.append(self.name)

        # meta
        if self.level == 'Cantrip':
            pt.append(f'{self.school} {self.level}')
        else:
            pt.append(f'{self.level} {self.school}')

        pt.append(f'Casting Time: {self.casting_time}')
        pt.append(f'Range: {self.range}')
        pt.append(f'Components: {self.components}')
        pt.append(f'Duration: {self.duration}')

        # description
        for line in self.description:
            if type(line) is str:
                pt.append(line)
            elif type(line) is List:
                pt.append(line.to_str())
            elif type(line) is Monster:
                pt.append('\n' + line.to_str(rules=rules) + '\n')
            elif type(line) is Table:
                pt.append('\n' + line.to_str() + '\n')
            else:
                pt.append(line.to_str(rules=rules) + '\n')

        return '\n'.join(pt)