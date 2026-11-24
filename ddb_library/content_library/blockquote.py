from .components import *
from .feature import Feature
from .option import Option
from .paragraph import Paragraph
from bs4 import BeautifulSoup

class Blockquote:
    def __init__(self, **kwargs):
        self.description = kwargs.get('description', [])
        self.__process_description__()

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
                elif d['content_type'] == 'Option':
                    d = Option(**d)
                elif d['content_type'] == 'Paragraph':
                    d = Paragraph(**d)
    
    def __process_html__(self, **kwargs):
        """Converts a HTML item to a dictionary.
        """
        debugging = kwargs.get('debugging', False)

        soup = BeautifulSoup(self.html.replace('\n',''), 'html.parser')

        self.description = []
        for tag in soup.find_all('p'):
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