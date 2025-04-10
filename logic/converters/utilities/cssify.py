import re
str = '//*[@name="accountAccessUsernameField"]'
tokens = ['//', 'input[@type="submit"]']
predicat_element = r'([\w\W]+)\['
predicat_attribute = r'[\w\W]+\[(.+)\]'


def find_first_word(text):
    first_word = ''
    for char in text:

        if char in ('/'):
            return (first_word, text[len(first_word):])
        first_word = first_word + char
    return (first_word, None)


def translator(tokens):
    selector = ''
    if len(tokens) > 0:
        first_token = tokens[0]
        if first_token == "/":
            selector += ':root'
            tokens.pop(0)
        elif first_token == '//':
            tokens.pop(0)
        for token in tokens:
            in_pracet = ''
            open_pracets = 0
            str = ''
            for char in token:
                if char.isalpha() and open_pracets == 0:
                    str += char
                elif char == '[':
                    open_pracets += 1
                    continue
                elif char == ']':
                    open_pracets -= 1
                if open_pracets > 0:
                    in_pracet += char




def pars(text):
    tokens = []
    if len(text) > 1:
        if text[0] == '/' and text[1] != '/':
            new_text = text[1:]
            tokens.append('/')
            if new_text:
                token = pars(new_text)
                tokens = [*tokens, *token]
        elif text[0] == '/' and text[1] == '/':
            tokens.append('//')
            new_text = text[2:]
            if new_text:
                token = pars(new_text)
                tokens = [*tokens, *token]

        elif text[0] == '.' and text[1] != '.':
            tokens.append('.')
            new_text = text[1:]
            if new_text:
                token = pars(new_text)
                tokens = [*tokens, *token]

        elif text[0] == '.' and text[1] == '.':
            tokens.append('..')
            new_text = text[2:]
            if new_text:
                token = pars(new_text)
                tokens = [*tokens, *token]

        else:
            word, remainder = find_first_word(text)
            tokens.append(word)
            if remainder:
                token = pars(remainder)
                tokens = [*tokens, *token]
    else:
        tokens.append(text)

    return tokens


tokens = pars(str)



def get_attributes(str):
    predictes = re.findall(r'\[[^[]+', str)
    elements = re.findall(r'([\w-]+)\[[^[]+', str)
    if elements: 
        element = elements[0]
    else: 
        element = None
    if len(predictes) < 1: 
        predictes.append(f'"{str}"')
    attributes = []
    for predicat in predictes:
        txt = predicat[1:-1]
        input = {}
        key = None
        value = None
        if txt[0] == '@':
            input['type'] = 'attribute'
            key, value = txt.split('=')
            if key:
                input['key'] = key[1:]
            if value:
                input['value'] = value
            else:
                input['value'] = None
        else:
            input['type'] = 'condition'

            if '=' in txt:
                key, value = txt.split('=')
            else:
                key = txt
            if key:
                input['key'] = key
            if value:
                input['value'] = value
            else:
                input['value'] = None
        attributes.append(input)
    return (element, attributes)


element, attr = get_attributes(str)


def pars_params(txt):
    param = ''
    params = []
    doub_quotes = 0
    single_quotes = 0
    for char in txt:
        if char == '"':
            if doub_quotes == 0 and single_quotes == 0:
                doub_quotes += 1
            else:
                doub_quotes -= 1
                params.append(param)
                param = ""
        elif char == "'":
            if single_quotes == 0 and doub_quotes == 0:
                single_quotes += 1
            else:
                single_quotes -= 1
                params.append(param)
                param = ""

        elif char == ',' and (single_quotes == 0 and doub_quotes == 0):
            if len(param) > 0:
                params.append(param)
                param = ""
        else:
            param += char

    return params


def pars_functions(str):
    functions = []
    func_name = ''
    open_praces = 0
    for char in str:
        if char not in ('(', ')'):
            func_name += char
        elif char == '(':
            open_praces += 1
            functions.append({'name': func_name, 'arguments': ''})
            func_name = ''
        elif char == ')':
            open_praces -= 1
        if open_praces > 0:
            if char != ')':
                functions[open_praces-1]['arguments'] += char
    for func in functions:
        args_len = len(func['arguments'])
        match args_len:
            case 0 if args_len == 0:
                pass
            case 1 if args_len == 1:
                if func['arguments'][0] in (')', '('):
                    func['arguments'] = ""
            case args_len if args_len > 1:
                if func['arguments'][0] == '(':
                    func['arguments'] = func['arguments'][1:]

                if func['arguments'][-1] == ')':
                    func['arguments'] = func['arguments'][:-1]

    return functions


def predicates_input_anlyzer(predicats):
    str = ''

    for predicate in predicats:
        
        if predicate['type'] == 'attribute':
            if predicate['value'][0] in ("'", '"'):
                predicate['value'] = predicate['value'][1:]
            if predicate['value'][-1] in ("'", '"'):
                predicate['value'] = predicate['value'][:-1]
            if predicate['key'] == 'id':
                str += f'#{predicate["value"]}'
            elif predicate['key'] == 'class':
                str += f'.{predicate["value"]}'
            else: 
                str += f'[{predicate["key"]}={predicate["value"]}]'
                
                
        elif predicate['type'] == 'condition':
            condition = []
            # functions = re.findall(r"([^(\"\']+)\(", predicate['key'])
            functions = pars_functions(predicate['key'])
            if len(functions) < 1: 
                if predicate['key'][0] == '[': 
                    predicate['key'] = predicate['key'][1:]
                if predicate ['key'][-1] == ']':
                    predicate['key'] = predicate['key'][:-1]                 
                    
                try: 
                    nth_of_type = int(predicate['key'])
                    condition.append({'name':'nth-of-type', 'key': 'nth-of-type', 'value': nth_of_type})
                except Exception as e: 
                    nth_of_type = None
            
            if predicate['value']:
                cond = {"name": "", "value": predicate['value'], "key": ''}
                condition.append(cond)
                for func in functions:
                    args = pars_params(func['arguments'])
                    if func['name'] == "text":
                            condition[0]['key'] = 'text' 
                    elif len(args) > 0 and args[0][0] == '@': 
                        condition[0]['key'] = args[0]
                    elif predicate['key'][0] == "@": 
                        condition[0]['key'] = predicate['key']
            
                if len(condition) > 0 and condition[0]['key'] == 'text':
                    str += f':contains({condition[0]['value']})'
                elif len(condition) > 0 and condition[0]['key'][0] == '@': 
                    str += f"[{condition[0]['key'][1:]}={condition[0]['value']}]"
                
            else:
                for func in functions:
                    args = pars_params(func['arguments'])
                    if func['name'] == 'contains':
                        cond = {"name": "contains", "value": args[-1], "key": ''}
                        condition.append(cond)
                    if func['name'] == "text":
                        if len(condition) > 0: 
                            condition[0]['key'] = 'text' 
                    elif len(args) > 0 and args[0][0] == '@': 
                        condition[0]['key'] = args[0]
                    elif predicate['key'][0] == "@": 
                        condition[0]['key'] = predicate['key']

                # if condition[0]['name'] == "contains":
                
                if len(condition) > 0 and condition[0]['key'] == 'text':
                    str += f':contains({condition[0]['value']})'
                elif  len(condition) > 0 and condition[0]['key'][0] == '@': 
                    str += f"[{condition[0]['key'][1:]}*={condition[0]['value']}]"
                elif len(condition) > 0 and condition[0]['key'] == 'nth-of-type': 
                    str += f":nth-of-type({condition[0]['value']})"
                
    return str 


def to_xpath(str): 
    css = ''
    try: 
        tokens = pars(str)
    except Exception as e: 
        raise(Exception("couldn't parse xpath"))

    for token in tokens: 
        if token.isalpha(): 
            css += f'{token} '
        elif token == '/': 
            css += f' >'
        elif token == '//': 
            pass 
        elif not token.isalpha(): 
            element, predicate = get_attributes(token)
            attr = predicates_input_anlyzer(predicate)
            if element: 
                css += f'{element}{attr} '
            elif attr:
                css += f'{attr} '

    return css 


print(to_xpath(str))