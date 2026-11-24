#from .list import List
from .paragraph import Paragraph

class Option:
    def __init__(self, **kwargs):
        self.name = kwargs.get('name', None)
        self.description = kwargs.get('description', [])
        self.process_description()
        
    def process_description(self):
        for d in self.description:
            if type(d) is str:
                d = Paragraph(text=d)
            elif type(d) is dict:
                if d['content_type'] == 'List':
                    #d = List(**d)
                    print('found option.list')
                elif d['content_type'] == 'Paragraph':
                    d = Paragraph(**d)
    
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