from .content import *
from bs4 import BeautifulSoup

class Figure(Content):
    def __init__(self, **kwargs):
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
        if self.url and tag:
            self.url = self.url.split('#')[0] + '#' + tag['id']
        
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