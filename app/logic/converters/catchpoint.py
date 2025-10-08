import re
import esprima
import logging
from  app.logic.converters.utilities.cssify import to_xpath as cssify
from  app.monitors_model import (ClickPathScript, NavigateEvent, JavaScriptEvent, 
        KeystrokesEvent,InterActionEvent, WaitCondition, TargetType, LocatorsType, 
        InterActionType, SelectOptionEvent, ListOptions, ValidationRule, ValidationType, ValidationTypeType
)
######################################################  regex and helper objects ######################################################
error_count = 0
escaped_quotes_pattern = r'\\\"'
env_variable_pattern = r"\${([\w][^\n}]+)}"
key_value_to_func_pattern = r",[^\n]([\w]+):([^,;]+)[}|)]"
scripts_list = []
function_set = set()

actions = ["clickMouseAndWait", 'clickAndWait',
           'clickMouse', 'click', 'typeKeys', 'type',
           'typeAndWait', 'open', 'select','runScriptAndWait',
           'runScript', 'select']

######################################################  regex and helper objects ######################################################
def get_logger(filename):
    logging.basicConfig(filename=filename,
                        format='%(asctime)s %(message)s',
                        filemode='a')

    # Creating an object
    logger = logging.getLogger()
    return logger


# text cleaning functions
def find_in_xpath(xpath_matchs, incorrect_xpath):
    for match in xpath_matchs:
        match_string = match.group(1)

        if incorrect_xpath in match_string:
            if match_string[-1] in ['"', "'"]:
                return match_string[:-1]
            else:
                return match_string


def normailize_xpath(text, search_pattern, width=70):
    matches = re.finditer(search_pattern, text)
    for match in matches:
        text = text.replace(match.group(), '"')
    return text


def remove_env_var_patterns(text, search_pattern):
    # Find all matches
    matches = re.finditer(search_pattern, text)
    for match in matches:
        text = text.replace(match.group(), match.group(1))
    return text

def key_value_to_func(text, search_pattern, width=70):
    matches = re.finditer(search_pattern, text)
    for match in matches:
        text = text.replace(match.group(), f"${
                            match.group(1)}('_{match.group(2)}'))")
    return text


def fix_xpath(xpath):

    open_pracets = 0
    sing_quote = 0
    double_quote = 0
    if xpath[0] not in ('/', '.') and not xpath[0].isalpha():
        return fix_xpath(xpath[1:])
    if xpath[0] != '/':
        xpath = f'//*[{xpath}'
    for char in xpath:
        if char == '[':
            open_pracets += 1

        elif char == ']':
            open_pracets -= 1

        elif char == '"':
            if double_quote > 0:
                double_quote -= 1
            else:
                double_quote += 1

        elif char == "'":
            if sing_quote > 0:
                sing_quote -= 1
            else:
                sing_quote += 1

    while sing_quote > 0:
        xpath = xpath + "'"
        sing_quote -= 1

    while double_quote > 0:
        xpath = xpath + '"'
        double_quote -= 1

    while open_pracets > 0:
        xpath = xpath + ']'
        open_pracets -= 1
    return xpath


def find_patterns_in_text(pattern, text):
    xpath_compiled = re.compile(pattern)
    xpath_matechs = xpath_compiled.finditer(text)
    return xpath_matechs

# --------------------------------------------------------------------------------------------#
# helper function to collect all commands uniquely


def find_call(nodes):
    for node in nodes:
        if node.type == 'CallExpression':
            function_set.add(node.callee.name)
        elif node.type == 'ExpressionStatement':
            find_call([node.expression])


# function that creates locators
def creat_locators(xpath_string):
    locators = []
    normalized_selector = normailize_xpath(
        xpath_string, escaped_quotes_pattern)
    selectors = normalized_selector.split(" or ")

    for selector in selectors:
        try:
            fixed_selector = fix_xpath(selector)

        except Exception as e:
            fixed_selector = selector

        try:
            locator = {"type": 'css', "value": cssify(fixed_selector)}

            if locator:
                locators.append(locator)
            dom_lcoator = {"type": "dom", "value": f'document.evaluate(`{
                selector}`,  document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue)'}
            locators.append(dom_lcoator)
        except Exception as e:
            fix_xpath(fixed_selector)
            dom_lcoator = {"type": "dom", "value": f'document.evaluate(`{
                selector}`,  document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue)'}
            locators.append(dom_lcoator)
    return locators

# deside what step is a command represents


def get_step(call_node):

    if call_node.callee.name in ("clickMouseAndWait", 'clickAndWait', 'clickMouse', 'click'):
        
        locators = creat_locators(call_node.arguments[0].value)
        locators_model = [LocatorsType(**locator) for locator in locators]
        target = TargetType(locators=locators_model)
        description = f"keystorkes on {locators[0]['value']}"
        
        click = InterActionEvent(type = InterActionType.click, description=description, target=target, wait=WaitCondition(waitfor='next_event'), )
         
        step = {
            "type": "click",
            "wait": {
                "waitFor": "next_event"
            },
            "target": {
                "locators": locators
            },
            "button": 0,
            "description": f"click on {locators[0]['value']}"
        }

        return [click]

    if call_node.callee.name in ('typeKeys', 'type', 'typeAndWait'):
        locators = creat_locators(call_node.arguments[0].value)
        locators_model = [LocatorsType(**locator) for locator in locators]
        textvalue = call_node.arguments[1].value
        target = TargetType(locators=locators_model)
        description = f"keystorkes on {locators[0]['value']}"
        
        keystroke = KeystrokesEvent(description=description, textValue=textvalue,
                                    masked=True, simulateBlurEvent=False, target=target, wait=WaitCondition( waitfor="next_event"))
        step = {
            "type": "keystrokes",
            "target": {
                "locators": locators
            },
            "masked": False,
            "simulateBlurEvent": False,
            "description": f"keystorkes on {locators[0]['value']}",
            "textValue": call_node.arguments[1].value
        }
        return [keystroke]

    if call_node.callee.name in ('open'):
        url = call_node.arguments[0].value
        description = F"Loading of {call_node.arguments[0].value}"
        wait = WaitCondition(waitfor="page_complete")
        navigation_event = NavigateEvent(url=url, wait=wait, type='navigate')
        step = {
            "type": "navigate",
            "wait": {
                "waitFor": "page_complete"
            },
            "description": F"Loading of {call_node.arguments[0].value}",
            "url": call_node.arguments[0].value
        }
        return [navigation_event]
    if call_node.callee.name in ('select'):
        locators = creat_locators(call_node.arguments[0].value)
        locators_model = [LocatorsType(**locator) for locator in locators]
        
        target = TargetType(locators=locators_model)
        description = f"keystorkes on {locators[0]['value']}"
        index = [ListOptions(index=call_node.arguments[1].value.split('=')[1])]
        select = SelectOptionEvent(description=description, selections=index, wait=WaitCondition(waitfor='next_event'), target=target)
        step = {
            "type": "selectOption",
            "target": {
                "locators": locators
            },
            "description": f"selectOption on {locators[0]['value']}",
            "selections": [{
                "index": call_node.arguments[1].value.split('=')[1],

            }]
        }
        return [select]

    if call_node.callee.name in ('runScriptAndWait', 'runScript'):
        jstext = call_node.arguments[0].value
        jsevent = JavaScriptEvent(description='script',javaScript=jstext, wait=WaitCondition(waitfor="network") )
        script = {
            "type": "javascript",
            "description": "script",
            "javaScript": call_node.arguments[0].value,
            "wait": {"waitFor": "network"}
        }
        return [jsevent]

# handle non action commands


def handle_non_actions(node):
    if node.callee.name in ('assertTextPresent', 'waitForTextPresent'):
        validation_rule = ValidationType(type=ValidationTypeType.content_match, match=node.arguments[0].value)
        v_r = {
            "value": {
                "type": "text_match",
                "failIfFound": False,
                "isRegex": False,
                "match": node.arguments[0].value
            },
            "type": "validation"
        }
        return validation_rule
    if node.callee.name in ('waitForBodyText', 'assertBodyText'):
        validation_rule = ValidationType(type=ValidationTypeType.content_match, match=node.arguments[0].value) 
        v_r = {
            'value': {
                "type": "content_match",
                "failIfFound": False,
                "isRegex": False,
                "match": node.arguments[0].value
            },
            "type": "validation"
        }
        return validation_rule

    if node.callee.name == 'assertElementPresent':
        locators = creat_locators(node.arguments[0].value)
        validation_rule = {
            'value': {
                "target": {
                    "locators": locators
                },
                "type": "element_match",
                "failIfFound": False,
                "isRegex": False,
                "match": ""
            },
            'type': 'validation'
        }
        return validation_rule


# adjust the the steps to move the validation from being a seprate step to incorprate it in a the previouse step to it


def add_validation(steps):
    validated_steps = []
    for step in steps:
        idx = len(validated_steps)
        if step.type in  (ValidationTypeType.content_match, ValidationTypeType.element_match):
            while steps[idx] and steps[idx].type in (ValidationTypeType.content_match, ValidationTypeType.element_match) and idx >= 0:
                idx -= 1
            prev_step = validated_steps[idx-1]

            if 'validation' in prev_step:
                prev_step.validate.append(step)
            else:
                prev_step.validate = [step]

        else:
            validated_steps.append(step)
    if len(validated_steps) > 0:
        validated_steps[-1].wait.waitfor = 'page_complete'
    print(validated_steps)
    return validated_steps


def get_tags(tag_field):
    if not isinstance(tag_field, str):
        return []
    tags = tag_field.split(',')
    tag_list = []
    for tag in tags:
        if tag:
            key, value = tag.split(":")
            tag_list.append(
                {"CONTEXT": 'context', "key": key.strip(), "value": value.strip()})
    return tag_list


# converts the CP to DT synthetic


def converter(nodes):
    steps = []
    for node in nodes:
        step_number = 0
        step = None
        result = None
        if node.type == 'CallExpression':
            # find click events
            if node.callee.name in actions:
                step = get_step(node)
            else:
                result = handle_non_actions(node)
        elif node.type == 'ExpressionStatement':
            step = converter([node.expression])
        if step:
            steps.append(*step)
        if result and  result['type'] in (ValidationTypeType.content_match, ValidationTypeType.element_match):
            steps.append(result)
        step_number += 1
    return steps


async def to_clickpath(script : str):
    if type(script) == str:
        # remove environment variable patterns
        no_env_var_patterns = remove_env_var_patterns(
            script, env_variable_pattern)
        # remove key value patterns in arguments and converting it to text
        cleaned = key_value_to_func(
            no_env_var_patterns, key_value_to_func_pattern)
       
        program = esprima.parseScript(cleaned).body
        
        find_call(program)

        steps = add_validation(converter(program))
        clickpath = ClickPathScript(events=steps)
        if len(clickpath.events)== 0: 
            return {"error": 'incorect JS syntax'}
        print("***************************")
        
        return clickpath
        if len(steps) > 0:

            monitor = {
                'name': f'',
                'frequencyMin': 15,
                'enabled': False,
                'locations': [],
                'manuallyAssignedApps': [],
                'tags': [],
                'type': "BROWSER",
                'script': {
                    "version": "1.0",
                    "type": "clickpath",
                    "events": steps
                },
                "keyPerformanceMetrics": {
                    "loadActionKpm": "VISUALLY_COMPLETE",
                    "xhrActionKpm": "VISUALLY_COMPLETE"
                },
            }
            return monitor


async def convert_json_collection_to_clickPath(tests):
    json_monitors = []
    for test in tests: 
        try:
            clickpath =  await to_clickpath(test.script); 
            
            monitor = {
                "name": test.name,
                "locations": test.locations,
                "enabled": False,
                "frequencyMin": test.frequancy,
                "manuallyAssignedApps": test.manuallyAssignedApps,
                "tags": [],
                "type": test.type,
                "script": clickpath
            }
            json_monitors.append(monitor)
        except Exception as e:
            # TODO: return a special type indicating failure for the frontend
            pass 
    return  json_monitors