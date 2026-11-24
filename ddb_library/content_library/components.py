from bs4 import BeautifulSoup

import re

RE_FEATURE = re.compile(
    r'^\s*(?P<full_name>'
        r'(?P<name>[^\.\?!:]+)'
        r'\s*(?P<punctuation>[\.\?!:])'
    r')'
    r'\s*(?P<description>.*)$',
)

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

    if tag_names == ['strong','em']:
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