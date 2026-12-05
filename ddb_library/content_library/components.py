from .content import Content
from .__monster_parser import construct_monster
from bs4 import BeautifulSoup
import re

RE_FEATURE = re.compile(
    r'^\s*(?P<full_name>'
        r'(?P<name>[^\.\?!:]+)'
        r'\s*(?P<punctuation>[\.\?!:])'
    r')'
    r'\s*(?P<description>.*)$',
)


def ability_score_modifier(ability_score):
    return int(ability_score/2 - 5)


def line_type(tag, **kwargs):
    # determine the first tag and the first tag inside of it
    tags = []
    tag_names = []
    if tag.name:
        if len(tag.contents) == 0:
            print(tag)
        c0 = tag.contents[0]

        # get around spells and magic items in feature names
        if c0.name == 'a' and len(tag.contents) > 2:
            c0 = tag.contents[2]
        
        if c0.name:
            tags.append(c0)
            tag_names.append(c0.name)
            c1 = c0.contents[0]
            if c1.name:
                tags.append(c1)
                tag_names.append(c1.name)

    if tag_names == ['a']:
        return 'description'
    
    elif tag_names == ['strong','em']:
        return 'feature'
    
    elif tag_names == ['em','strong']:
        return 'feature'
    
    elif tag_names == ['strong']:
        return 'option'
    
    elif tag_names == ['em']:
        if ':' in c0.get_text():
            return 'description'
        elif '.' in c0.get_text():
            return 'option'
        else:
            return 'unknown'
        
    elif tag_names == ['em','span']:
        if 'Serif-Character-Style_Inline-Subhead-Serif' in c1.get('class', []):
            return 'feature'
        else:
            return 'unknown'
        
    elif tag_names == ['span']:
        if 'Sans-Serif-Character-Styles_Inline-Subhead-Sans-Serif' in c0.get('class', []):
            return 'feature'
        elif 'Sans-Serif-Character-Styles_Bold-Italic-Sans-Serif' in c0.get('class', []):
            return 'feature'
        elif 'Serif-Character-Style_Inline-Subhead-Serif' in c0.get('class', []):
            return 'feature'
        elif 'Sans-Serif-Character-Styles_Bold-Sans-Serif' in c0.get('class', []):
            return 'option'
        elif 'Serif-Character-Style_Bold-Serif' in c0.get('class', []):
            return 'option'
        elif 'CharOverride-2' in c0.get('class', []):
            return 'option'
        elif 'CharOverride-3' in c0.get('class', []):
            return 'option'
        else:
            return 'unknown'
        
    elif tag_names == ['span','a']:
        if 'Sans-Serif-Character-Styles_Inline-Subhead-Sans-Serif' in c0.get('class', []):
            return 'feature'
        elif 'Sans-Serif-Character-Styles_Bold-Italic-Sans-Serif' in c0.get('class', []):
            return 'feature'
        elif 'Serif-Character-Style_Inline-Subhead-Serif' in c0.get('class', []):
            return 'feature'
        elif 'Sans-Serif-Character-Styles_Italic-Sans-Serif' in c0.get('class', []):
            return 'feature'
        elif 'Sans-Serif-Character-Styles_Bold-Sans-Serif' in c0.get('class', []):
            return 'option'
        else:
            return 'unknown'
        
    elif tag_names == []:
        return 'description'
    
    else:
        return 'unknown'


def __process_content__(content):
    if type(content) is str:
        return Paragraph(text=content)
    
    elif type(content) is dict:
        if content['content_type'] == 'Blockquote':
            return Blockquote(**content)
        elif content['content_type'] == 'Feature':
            return Feature(**content)
        elif content['content_type'] == 'Figure':
            return Figure(**content)
        elif content['content_type'] == 'List':
            return List(**content)
        elif content['content_type'] == 'Monster':
            return Monster(**content)
        elif content['content_type'] == 'Option':
            return Option(**content)
        elif content['content_type'] == 'Paragraph':
            return Paragraph(**content)
        elif content['content_type'] == 'Spell':
            return Spell(**content)
        elif content['content_type'] == 'Table':
            return Table(**content)

    return content


class Blockquote:
    """A blockquote"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        description : list
            The blockquote's description.
        
        html : str
            HTML containing the blockquote. If provided it will be parsed to determine 
            the blockquote's description.
        """
        self.description = kwargs.get('description', [])

        self.__process_description__()

        self.html = kwargs.get('html', None)
        if self.html: self.__process_html__(**kwargs)

    def __process_description__(self):
        self.description = [__process_content__(d) for d in self.description]
    
    def __process_html__(self, **kwargs):
        """Converts a HTML item to a dictionary.
        """
        debugging = kwargs.get('debugging', False)

        soup = BeautifulSoup(self.html.replace('\n',''), 'html.parser')

        block = soup.find('blockquote')
        if not block: return

        self.description = []
        for tag in block.contents:
            if not tag.name: continue

            ltype = line_type(tag)
            if ltype in ['description','unknown']:
                self.description.append(Paragraph(text=tag.get_text().strip()))

            elif ltype == 'feature':
                m = RE_FEATURE.match(tag.get_text().strip())
                if not m and debugging: print(tag.get_text())
                self.description.append(Feature(name=m['full_name'], description=[Paragraph(text=m['description'])]))
            
            elif ltype == 'option':
                m = RE_FEATURE.match(tag.get_text().strip())
                if m:
                    self.description.append(Option(name=m['full_name'], description=[Paragraph(text=m['description'])]))
                else:
                    self.description.append(Option(name=tag.get_text().strip(), description=[]))
    
    def to_dict(self):
        return {
            'content_type': 'Blockquote',
            'description': [d.to_dict() for d in self.description],
        }
    
    def to_markdown(self, **kwargs):
        br = kwargs.get('br', '  ')
        return '\n'.join([f'> {d.to_markdown(**kwargs)}{br}' for d in self.description])

    def to_str(self, **kwargs):
        return '\n'.join([d.to_str() for d in self.description])


class Feature:
    """A named feature"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        name : str
            The feature's name including punctuation.
        
        description : list
            The feature's description.
        
        html : str
            HTML containing a description of the feature. If provided it will be parsed to determine 
            the feature's properties.
        """
        self.name = kwargs.get('name', None)

        self.description = kwargs.get('description', [])
        self.__process_description__()

    def __process_description__(self):
        self.description = [__process_content__(d) for d in self.description]

    def to_dict(self):
        return {
            'content_type': 'Feature',
            'name': self.name,
            'description': [d.to_dict() for d in self.description],
        }
    
    def to_markdown(self, **kwargs):
        br = kwargs.get('br', '  \n')
        return f'_**{self.name}**_ {br.join([d.to_markdown(**kwargs) for d in self.description])}'

    def to_str(self, **kwargs):
        br = kwargs.get('br', '\n')
        return f'{self.name} {br.join([d.to_str() for d in self.description])}'


class Figure(Content):
    """A figure"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        book_path : str
            A string constructed from header names that indicate the figure's location in its book.
        
        url : str
            The URL for a webpage containing the figure.
        
        artist : str
            The name of the artist who created the figure's image.
        
        src : str
            The URL for the figure's image.
        
        caption : str
            The caption text that accompanies the figure's image.
        
        html : str
            HTML containing a description of the figure. If provided it will be parsed to determine 
            the figure's properties.
        """
        self.book_path = kwargs.get('book_path', None)
        self.url = kwargs.get('url', None)

        self.artist = kwargs.get('artist', None)
        self.src = kwargs.get('src', None)
        self.caption = kwargs.get('caption', None)

        self.html = kwargs.get('html', None)
        if self.html: self.__process_html__()

    def __process_html__(self):
        """Converts a HTML item to a dictionary.
        """
        soup = BeautifulSoup(self.html.replace('\n',''), 'html.parser')

        # header
        tag = soup.find('figure')
        if tag:
            self.id = tag.get('id', None)
            if self.url and self.id:
                self.url = self.url.split('#')[0] + '#' + self.id
        
        tag = soup.find('span', class_='artist-credit')
        if tag: self.artist = tag.get_text()
    
        tag = soup.find('img')
        if tag: self.src = tag['src']
    
        tag = soup.find('figcaption')
        if tag: self.caption = tag.get_text()
    
    def __repr__(self):
        return f'{self.to_dict()}'

    def to_dict(self):
        return {
            'content_type': 'Figure',
            'book_path': self.book_path,
            'url': self.url,
            'artist': self.artist,
            'src': self.src,
            'caption': self.caption,
        }

    def to_markdown(self):
        """
        Converts the figure to a markdown formatted string.
        
        Returns
        -------
        text : str
            Markdown figure.
        """

        text = f'![]({self.src})'
        if self.url:
            text = f'[{text}]({self.url})'
        
        return text


class Item(Content):
    """An D&D item"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        id : str
            A unique identifier.
        
        name : str
            The item's name.
        
        book_path : str
            A string constructed from header names that indicate the item's location in its book.
        
        url : str
            The URL for a webpage containing the item.
        
        description : list
            The item's description.

        figure : Figure
            A figure containing an image of the item.
        
        html : str
            HTML containing a description of the item. If provided it will be parsed to determine 
            the item's properties.
        """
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
        self.description = [__process_content__(d) for d in self.description]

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
        options = {
            'br': br,
            'header': f'h{int(header[1])+1}',
            'rules': rules,
        }
        for line in self.description:
            if type(line) is List:
                pt.append(line.to_markdown(**options))
            elif type(line) is Table:
                pt.append('\n' + line.to_markdown(**options) + '\n')
            else:
                pt.append(line.to_markdown(**options) + '\n')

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


class List(Content):
    """A list of one or more content types"""
    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        
        book_path : str
            A string constructed from header names that indicate the lists's location in its book.
        
        url : str
            The URL for a webpage containing the list.
        
        list_type : str
            Either ``'ordered'`` or ``'unordered'``.
        
        list_items : list
            The content type the comprise the list.
        
        html : str
            HTML containing the list. If provided it will be parsed to determine the list's properties.
        """
        self.book_path = kwargs.get('book_path', None)
        self.url = kwargs.get('url', None)

        self.list_type = kwargs.get('list_type', None)
        self.list_items = kwargs.get('list_items', [])
        self.__process_list_items__()

        self.html = kwargs.get('html', None)
        if self.html: self.__process_html__()

    def __process_list_items__(self):
        self.list_items = [__process_content__(d) for d in self.list_items]

    def __process_html__(self):
        """
        Extracts parameters from html.
        """
        soup = BeautifulSoup(self.html.replace('\n',''), 'html.parser')

        #tag = soup.contents[0]
        tag = soup.find(['ol','ul'])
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
            pt.append(f'{prefix} {li.to_markdown(**kwargs)}')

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


class MagicItem(Content):
    """A D&D magic item"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        id : str
            A unique identifier.
        
        name : str
            The magic item's name.
        
        book_path : str
            A string constructed from header names that indicate the magic item's location in its book.
        
        url : str
            The URL for a webpage containing the magic item.
        
        type : str
            The magic item's type.
        
        subtype : str
            The magic item's subtype or ``None`` if the magic item has no subtype.
        
        rarity : str
            The magic item's rarity.
        
        attunement : str
            The magic item's attunement requirements or ``None`` if the magic item has none.
        
        description : list
            The magic item's description.
        
        figure : Figure
            A figure containing an image of the magic item.
        
        html : str
            HTML containing a description of the magic item. If provided it will be parsed to determine 
            the magic item's properties.
        """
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
        self.description = [__process_content__(d) for d in self.description]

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
        options = {
            'br': br,
            'header': f'h{int(header[1])+1}',
            'rules': rules,
        }
        for line in self.description:
            if type(line) is List:
                pt.append(line.to_markdown(**options))
            elif type(line) is Monster:
                pt.append('\n' + line.to_markdown(**options) + '\n')
            elif type(line) is Table:
                pt.append('\n' + line.to_markdown(**options) + '\n')
            else:
                pt.append(line.to_markdown(**options) + '\n')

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


class Monster(Content):
    """A D&D Monster"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        id : str
            A unique identifier.
        
        name : str
            The monster's name.
        
        book_path : str
            A string constructed from header names that indicate the monster's location in its book.
        
        url : str
            The URL for a webpage containing the monster.
        
        size : str
            The monster's size.
        
        type : str
            The monster's type.

        subtype : str
            The monster's subtype.
        
        alignment : str
            The monster's alignment.

        armor_class : str
            The monster's armor class.
        
        initiative : str
            The monster's initiative bonus. 
            If not present then an initiative bonus is generated from the monster's Dexterity ability score.
        
        hit_points : str
            The monster's hit points.
        
        speed : str
            The monster's speed.
        
        ability_scores : dict
            The monster's ability scores.
        
        saving_throws : dict
            The monster's saving throws.
        
        skills : str
            The monster's skills.
        
        damage_vulnerabilities : str
            The monster's damage vulnerabilities.
        
        damage_resistances : str
            The monster's damage resistances.

        damage_immunities : str
            The monster's damage immunities.
        
        condition_immunities : str
            The monster's condition immunities.
        
        gear : str
            The monster's gear.
        
        senses : str
            The monster's senses.

        languages : str
            The monster's languages.

        challenge : str
            The monster's challenge rating.

        xp : str
            The monster's combat XP value.
        
        proficiency_bonus : str
            The monster's proficiency bonus.
        
        traits : list
            The monster's traits.
        
        actions : list
            The monster's actions.
        
        bonus_actions : list
            The monster's bonus actions.

        reactions : list
            The monster's reactions.

        legendary_actions : list
            The monster's legendary actions.

        mythic_actions : list
            The monster's mythic actions.
        
        roleplaying_information : list
            The monster's roleplaying information.
        
        figure : Figure
            A figure containing an image of the magic item.
        
        html : str
            HTML containing a description of the monster. If provided it will be parsed to determine 
            the monster's properties.
        """
        self.id = kwargs.get('id', None)
        self.name = kwargs.get('name', None)
        self.url = kwargs.get('url', None)
        self.book_path = kwargs.get('book_path', None)

        self.size = kwargs.get('size', None)
        self.type = kwargs.get('type', None)
        self.subtype = kwargs.get('subtype', None)
        self.alignment = kwargs.get('alignment', None)

        self.armor_class = kwargs.get('armor class', None)
        self.initiative = kwargs.get('initiative', None)
        self.hit_points = kwargs.get('hit points', None)
        self.speed = kwargs.get('speed', {})

        self.ability_scores = kwargs.get('ability scores', {})

        self.saving_throws = kwargs.get('saving throws', {})
        self.skills = kwargs.get('skills', {})
        self.damage_vulnerabilities = kwargs.get('damage vulnerabilities', None)
        self.damage_resistances = kwargs.get('damage resistance', None)
        self.damage_immunities = kwargs.get('damage immunities', None)
        self.condition_immunities = kwargs.get('condition immunities', None)
        self.gear = kwargs.get('gear', None)
        self.senses = kwargs.get('senses', {})
        self.languages = kwargs.get('languages', None)
        self.challenge = kwargs.get('challenge', None)
        self.xp = kwargs.get('xp', None)
        self.proficiency_bonus = kwargs.get('proficiency bonus', None)

        self.traits = kwargs.get('traits', [])
        self.actions = kwargs.get('actions', [])
        self.bonus_actions = kwargs.get('bonus actions', [])
        self.reactions = kwargs.get('reactions', [])
        self.legendary_actions = kwargs.get('legendary actions', [])
        self.mythic_actions = kwargs.get('mythic actions', [])
        self.roleplaying_information = kwargs.get('roleplaying information', [])

        self.figure = kwargs.get('figure', None)
        self.__process_contents__()

        self.html = kwargs.get('html', None)
        if self.html: self.__process_html__(**kwargs)

    def __getitem__(self, key):
        return self.__dict__[key.replace(' ', '_')]

    def __process_contents__(self):
        self.traits = [__process_content__(c) for c in self.traits]
        self.actions = [__process_content__(c) for c in self.actions]
        self.bonus_actions = [__process_content__(c) for c in self.bonus_actions]
        self.reactions = [__process_content__(c) for c in self.reactions]
        self.legendary_actions = [__process_content__(c) for c in self.legendary_actions]
        self.mythic_actions = [__process_content__(c) for c in self.mythic_actions]
        self.roleplaying_information = [__process_content__(c) for c in self.roleplaying_information]
        if self.figure: self.figure = __process_content__(self.figure)
    
    def __process_html__(self, **kwargs):
        mon = construct_monster(self.html, rules='2014', debugging=kwargs.get('debugging', False))
        url = mon.pop('url', None)
        if self.url and url:
            self.url = self.url.split('#')[0] + '#' + url

        for k, v in mon.items():
            self[k] = v

        self.__process_contents__()

        if not self.initiative:
            if 'Dexterity' in self.ability_scores:
                self.initiative = ability_score_modifier(self.ability_scores['Dexterity'])
    
    def __repr__(self):
        return f'{self.to_dict()}'
    
    def __setitem__(self, key, value):
        self.__dict__[key.replace(' ', '_')] = value
    
    def to_dict(self):
        return {
            'content_type': 'Monster',
            'id': self.id,
            'name': self.name,
            'url': self.url,
            'book_path': self.book_path,
            'size': self.size,
            'type': self.type,
            'subtype': self.subtype,
            'alignment': self.alignment,
            'armor class': self.armor_class,
            'initiative': self.initiative,
            'hit points': self.hit_points,
            'speed': self.speed,
            'ability scores': self.ability_scores,
            'saving throws': self.saving_throws,
            'skills': self.skills,
            'damage vulnerabilities': self.damage_vulnerabilities,
            'damage resistances': self.damage_resistances,
            'damage immunities': self.damage_immunities,
            'condition immunities': self.condition_immunities,
            'gear': self.gear,
            'senses': self.senses,
            'languages': self.languages,
            'challenge': self.challenge,
            'xp': self.xp,
            'proficiency bonus': self.proficiency_bonus,
            'traits': [x.to_dict() for x in self.traits],
            'actions': [x.to_dict() for x in self.actions],
            'bonus actions': [x.to_dict() for x in self.bonus_actions],
            'reactions': [x.to_dict() for x in self.reactions],
            'legendary actions': [x.to_dict() for x in self.legendary_actions],
            'mythic actions': [x.to_dict() for x in self.mythic_actions],
            'roleplaying information': [x.to_dict() for x in self.roleplaying_information],
            'figure': self.figure.to_dict() if self.figure else None,
        }

    def challenge_rating(self):
        """
        Monster CR in decimal form.

        Returns
        -------
        cr : float
            The monster's challenge rating in decimal form. Returns ``None`` if missing.
        """
        if type(self.challenge) is not str:
            return None
        
        m = re.match(r'(?P<numerator>\d+)(?:/(?P<denominator>\d+))?', self.challenge)
        if m:
            n, d = m.groups(1)
            return n/d
        else:
            return None
    
    def is_legendary(self):
        """
        Returns ``True`` if the monster is legendary.

        Returns
        -------
        ans : bool
            ``True`` if the monster has any legendary actions.
        """
        if self.legendary_actions:
            return True
        else:
            return False

    def is_mythic(self):
        """
        Returns ``True`` if the monster is mythic.

        Returns
        -------
        ans : bool
            ``True`` if the monster has any mythic actions.
        """
        if self.mythic_actions:
            return True
        else:
            return False

    def to_markdown(self, **kwargs):
        """
        Converts the monster to a markdown string.

        Parameters
        ----------
        br : str
            The line break method used to separate lines. Any string can be used, but typically either ``'  '`` or ``'\n'``.
            Default value ``'  '``.
        
        header : str
            The base header used for the stat block. 
            Default value ``'h3'``.
        
        rules : str
            Determines how the stat block is formatted, either ``'2014'`` or ``'2024'``. 
            If ``'2014'`` the stat block will be formatted to match monsters published under the 2014 rules (5e), 
            and if ``'2024'`` the format will match those published under the 2024 rules (5.5e).
            Default value ``'2024'``.
        
        Returns
        -------
        text : str
            Markdown monster stat block.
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

        if self.subtype:
            pt.append(f'_{self.size} {self.type} ({self.subtype}), {self.alignment}_' + br)
        else:
            pt.append(f'_{self.size} {self.type}, {self.alignment}_' + br)

        pt.append(f'**Armor Class** {self.armor_class}' + br)
        
        pt.append(f'**Initiative** {self.initiative:+d}' + br)
        
        pt.append(f'**Hit Points** {self.hit_points}' + br)

        speed = ', '.join([f'{k} {v}' for k, v in self.speed.items()])
        pt.append(f'**Speed** {speed[5:]}' + br)
        pt.append('')

        ## abilities
        def ability_score_modifier(ability_score):
            return int(ability_score/2 - 5)

        if rules == '2014':
            for k, v in self.ability_scores.items(): # 2014
                pt.append(f'**{k[0:3].upper()}** {v} ({ability_score_modifier(int(v)):+d})' + br)
        elif rules == '2024':
            pt.append(f'| Ability | Score | Mod | Save |')
            pt.append(f'|:-------:|------:|:---:|:----:|')
            for k, v in self.ability_scores.items():
                m = ability_score_modifier(int(v))
                s = self.saving_throws.get(k, m)
                pt.append(f'| **{k[0:3].upper()}** | {v:3d} | {m:+4d} | {s:+5d} |')
        pt.append('')

        ## tidbits
        if self.saving_throws: 
            if rules == '2014':
                pt.append('**Saving Throws** ' + ', '.join([f'{k[0:3].upper()} {v:+d}' for k, v in self.saving_throws.items()]) + br)
        
        if self.skills: pt.append('**Skills** ' + ', '.join([f'{k} {v:+d}' for k, v in self.skills.items()]) + br)

        if self.damage_vulnerabilities: 
            if rules == '2014':
                pt.append(f'**Damage Vulnerabilities** {self.damage_vulnerabilities}' + br)
            elif rules == '2024':
                pt.append(f'**Vulnerabilities** {self.damage_vulnerabilities}' + br)
        
        if self.damage_resistances: 
            if rules == '2014':
                pt.append(f'**Damage Resistances** {self.damage_resistances}' + br)
            elif rules == '2024':
                pt.append(f'**Resistances** {self.damage_resistances}' + br)

        if rules == '2014':
            if self.damage_immunities: 
                pt.append(f'**Damage Immunities** {self.damage_immunities}' + br)
            
            if self.condition_immunities: 
                pt.append(f'**Condition Immunities** {self.condition_immunities}' + br)

        elif rules == '2024':
            immunities = []
            if self.damage_immunities:    immunities.append(self.damage_immunities)
            if self.condition_immunities: immunities.append(self.condition_immunities)
            if immunities:
                pt.append('**Immunities** ' + '; '.join(immunities) + br)
        
        if self.senses:
            if rules == '2014':
                pt.append('**Senses** ' + ', '.join([f'{k} {v}' for k, v in self.senses.items()]) + br)
            
            elif rules == '2024': 
                senses = ', '.join([f'{k} {v}' for k, v in self.senses.items() if k != 'Passive Perception'])
                senses += '; Passive Perception ' + str(self.senses['Passive Perception'])
                pt.append(f'**Senses** {senses}' + br)
        
        if self.languages: pt.append(f'**Languages** {self.languages}' + br)

        if type(self.proficiency_bonus) is int:
            pb = f'{self.proficiency_bonus:+d}'
        else:
            pb = f'{self.proficiency_bonus}'
        
        if self.challenge:
            if rules == '2014':
                pt.append(f'**Challenge** {self.challenge} ({self.xp:,d} XP)' + br)
            elif rules == '2024':
                pt.append(f'**CR** {self.challenge} (XP {self.xp}; PB {pb})' + br)
        
        if self.proficiency_bonus:
            if rules == '2014':
                pt.append(f'**Proficiency Bonus** {pb}' + br)

        pt.append('')


        hd = (int(header[1]) + 1) * '#'
        options = {
            'br': br,
            'header': f'h{int(header[1])+1}',
            'rules': rules,
        }

        # traits
        if self.traits:
            pt.append(f'{hd} Traits')
            for trait in self.traits:
                pt.append(trait.to_markdown(**options) + '\n')
            pt.append('')

        # actions
        if self.actions:
            pt.append(f'{hd} Actions')
            for action in self.actions:
                pt.append(action.to_markdown(**options) + '\n')
            pt.append('')

        # bonus actions
        if self.bonus_actions:
            pt.append(f'{hd} Bonus Actions')
            for action in self.bonus_actions:
                pt.append(action.to_markdown(**options) + '\n')
            pt.append('')

        # reactions
        if self.reactions:
            pt.append(f'{hd} Reactions')
            for action in self.reactions:
                pt.append(action.to_markdown(**options) + '\n')
            pt.append('')

        # legendary actions
        if self.legendary_actions:
            pt.append(f'{hd} Legendary Actions')
            for action in self.legendary_actions:
                pt.append(action.to_markdown(**options) + '\n')
            pt.append('')

        # legendary actions
        if self.mythic_actions:
            pt.append(f'{hd} Mythic Actions')
            for action in self.mythic_actions:
                pt.append(action.to_markdown(**options) + '\n')
            pt.append('')

        # roleplaying information
        if self.roleplaying_information:
            pt.append(f'{hd} Roleplaying Information')
            for action in self.roleplaying_information:
                pt.append(action.to_markdown(**options) + '\n')
            pt.append('')

        if self.figure:
            pt.append(self.figure.to_markdown() + '\n')
        
        return '\n'.join(pt)
    
    def to_str(self, rules='2024'):
        """
        Converts the monster to a plain text string.

        Parameters
        ----------
        rules : str
            Determines how the stat block is formatted, either ``'2014'`` or ``'2024'``. 
            If ``'2014'`` the stat block will be formatted to match monsters published under the 2014 rules (5e), 
            and if ``'2024'`` the format will match those published under the 2024 rules (5.5e).
            Default value ``'2024'``.
        
        Returns
        -------
        text : str
            Plain text monster stat block.
        """
        pt = []
        
        # name
        pt.append(self.name)

        if self.subtype:
            pt.append(f'{self.size} {self.type} ({self.subtype}), {self.alignment}')
        else:
            pt.append(f'{self.size} {self.type}, {self.alignment}')

        pt.append(f'Armor Class {self.armor_class}')
        
        pt.append(f'Initiative {self.initiative:+d}')
        
        pt.append(f'Hit Points {self.hit_points}')

        speed = ', '.join([f'{k} {v}' for k, v in self.speed.items()])
        pt.append(f'Speed {speed[5:]}')
        pt.append('')

        ## abilities
        def ability_score_modifier(ability_score):
            return int(ability_score/2 - 5)

        if rules == '2014':
            for k, v in self.ability_scores.items(): # 2014
                pt.append(f'{k[0:3].upper()} {v} ({ability_score_modifier(int(v)):+d})')
        elif rules == '2024':
            pt.append(f'Ability Mod Save')
            for k, v in self.ability_scores.items():
                m = ability_score_modifier(int(v))
                s = self.saving_throws.get(k, m)
                pt.append(f'{k[0:3].upper()} {v:3d}{m:+4d}{s:+5d}')
        pt.append('')

        ## tidbits
        if self.saving_throws: 
            if rules == '2014':
                pt.append('Saving Throws ' + ', '.join([f'{k[0:3].upper()} {v:+d}' for k, v in self.saving_throws.items()]))
        
        if self.skills: pt.append('Skills ' + ', '.join([f'{k} {v:+d}' for k, v in self.skills.items()]))

        if self.damage_vulnerabilities: 
            if rules == '2014':
                pt.append(f'Damage Vulnerabilities {self.damage_vulnerabilities}')
            elif rules == '2024':
                pt.append(f'Vulnerabilities {self.damage_vulnerabilities}')
        
        if self.damage_resistances: 
            if rules == '2014':
                pt.append(f'Damage Resistances {self.damage_resistances}')
            elif rules == '2024':
                pt.append(f'Resistances {self.damage_resistances}')

        if rules == '2014':
            if self.damage_immunities: 
                pt.append(f'Damage Immunities {self.damage_immunities}')
            
            if self.condition_immunities: 
                pt.append(f'Condition Immunities {self.condition_immunities}')

        elif rules == '2024':
            immunities = []
            if self.damage_immunities:    immunities.append(self.damage_immunities)
            if self.condition_immunities: immunities.append(self.condition_immunities)
            if immunities:
                pt.append('Immunities ' + '; '.join(immunities))
        
        if self.senses:
            if rules == '2014':
                pt.append('Senses ' + ', '.join([f'{k} {v}' for k, v in self.senses.items()]))
            
            elif rules == '2024': 
                senses = ', '.join([f'{k} {v}' for k, v in self.senses.items() if k != 'Passive Perception'])
                senses += '; Passive Perception ' + str(self.senses['Passive Perception'])
                pt.append(f'Senses {senses}')
        
        if self.languages: pt.append(f'Languages {self.languages}')

        if type(self.proficiency_bonus) is int:
            pb = f'{self.proficiency_bonus:+d}'
        else:
            pb = f'{self.proficiency_bonus}'
        
        if self.challenge:
            if rules == '2014':
                pt.append(f'Challenge {self.challenge} ({self.xp:,d} XP)')
            elif rules == '2024':
                pt.append(f'Challenge {self.challenge} (XP {self.xp}; PB {pb})')
        
        if self.proficiency_bonus:
            if rules == '2014':
                pt.append(f'Proficiency Bonus {pb}')

        pt.append('')

        def feature_to_str(f):
            if type(f) is str: return f

            name = f['name']
            ft = []
            for line in f['description']:
                if type(line) is dict:
                    ft.append(option_list_to_str(line))
                else:
                    ft.append(line)
            return f'{name}. ' + '\n'.join(ft)

        def option_list_to_str(option_list):
            list_type = option_list['list_type']
            i = 0
            ot = []
            for li in option_list['list_items']:
                i += 1
                prefix = f' {i}.' if list_type == 'ordered' else ' *'
                ot.append(f'{prefix} {feature_to_str(li)}')
            return '\n'.join(ot)

        # traits
        if self.traits:
            pt.append('Traits')
            for trait in self.traits:
                pt.append(trait.to_str())
            pt.append('')

        # actions
        if self.actions:
            pt.append('Actions')
            for action in self.actions:
                pt.append(action.to_str())
            pt.append('')

        # bonus actions
        if self.bonus_actions:
            pt.append('Bonus Actions')
            for action in self.bonus_actions:
                pt.append(action.to_str())
            pt.append('')

        # reactions
        if self.reactions:
            pt.append('Reactions')
            for action in self.reactions:
                pt.append(action.to_str())
            pt.append('')

        # legendary actions
        if self.legendary_actions:
            pt.append('Legendary Actions')
            for action in self.legendary_actions:
                pt.append(action.to_str())
            pt.append('')

        # legendary actions
        if self.mythic_actions:
            pt.append('Mythic Actions')
            for action in self.mythic_actions:
                pt.append(action.to_str())
            pt.append('')

        # roleplaying information
        if self.roleplaying_information:
            pt.append('Roleplaying Information')
            for action in self.roleplaying_information:
                pt.append(action.to_str())
            pt.append('')
        
        return '\n'.join(pt)


class Option:
    """A named option"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        name : str
            The option's name including punctuation.
        
        description : list
            The option's description.
        
        html : str
            HTML containing a description of the option. If provided it will be parsed to determine 
            the option's properties.
        """
        self.name = kwargs.get('name', None)

        self.description = kwargs.get('description', [])
        self.__process_description__()
        
    def __process_description__(self):
        self.description = [__process_content__(d) for d in self.description]
    
    def to_dict(self):
        return {
            'content_type': 'Option',
            'name': self.name,
            'description': [d.to_dict() for d in self.description],
        }
    
    def to_markdown(self, **kwargs):
        br = kwargs.get('br', '  \n')
        return f'**{self.name}** {br.join([d.to_markdown(**kwargs) for d in self.description])}'

    def to_str(self, **kwargs):
        br = kwargs.get('br', '\n')
        return f'{self.name} {br.join([d.to_str() for d in self.description])}'


class Paragraph:
    """A paragraph"""

    def __init__(self, text='', **kwargs):
        """
        Constructor

        Parameters
        ----------
        text : str
            The plain text of the paragraph.
        
        html : str
            HTML containing the paragraph. If present it will be used to extract the paragraph's text.
        """
        self.text = text
        self.html = kwargs.get('html', None)

        if self.html: self.__process_html__()

    def __process_html__(self):
        """Converts HTML into plain text.
        """
        soup = BeautifulSoup(self.html, 'html.parser')

        self.text = soup.get_text().strip()

    def to_dict(self):
        return self.text
    
    def to_markdown(self, **kwargs):
        return self.text

    def to_str(self, **kwargs):
        return self.text


class Spell(Content):
    """A D&D Spell"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        id : str
            A unique identifier.
        
        name : str
            The spell's name.
        
        book_path : str
            A string constructed from header names that indicate the spell's location in its book.
        
        url : str
            The URL for a webpage containing the spell.
        
        level : str
            The spell's level.
        
        school : str
            The spell's school of magic.
        
        casting_time : str
            The spell's casting time.
        
        range : str
            The spell's range.
        
        components : str
            The spell's components.
        
        description : list
            The spell's description.
        
        figure : Figure
            A figure containing an image of the spell.
        
        html : str
            HTML containing a description of the spell. If provided it will be parsed to determine 
            the spell's properties.
        """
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
        self.description = [__process_content__(d) for d in self.description]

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
        options = {
            'br': br,
            'header': f'h{int(header[1])+1}',
            'rules': rules,
        }
        for line in self.description:
            if type(line) in [Monster,Table]:
                pt.append('\n' + line.to_markdown(**options) + '\n')
            #elif type(line) is List:
            #    pt.append(line.to_markdown())
            else:
                pt.append(line.to_markdown(**options) + '\n')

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


class Table(Content):
    """A table"""

    def __init__(self, **kwargs):
        """
        Constructor

        Parameters
        ----------
        id : str
            A unique identifier.
        
        name : str
            The table's name. If not present then ``None``.
        
        book_path : str
            A string constructed from header names that indicate the table's location in its book.
        
        url : str
            The URL for a webpage containing the table.
        
        head : str
            The table's header section.
        
        body : str
            The table's body section.
        
        body_tags : str
            The table's body tags.
        
        html : str
            HTML containing a description of the table. If provided it will be parsed to determine 
            the table's properties.
        """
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