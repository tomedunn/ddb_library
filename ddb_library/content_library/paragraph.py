class Paragraph:
    def __init__(self, text='', **kwargs):
        self.text = text

    def to_dict(self):
        return self.text
    
    def to_markdown(self, **kwargs):
        return self.text

    def to_str(self, **kwargs):
        return self.text