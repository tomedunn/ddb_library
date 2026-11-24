class Paragraph:
    def __init__(self, **kwargs):
        self.text = kwargs.get('text', '')

    def to_dict(self):
        return self.text
    
    def to_markdown(self, **kwargs):
        return self.text

    def to_str(self, **kwargs):
        return self.text