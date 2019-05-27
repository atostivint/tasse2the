# -*- coding: utf-8 -*-

from __future__ import print_function

class Genre:
    FEMININ = 1
    MASCULIN = 2

class PremiereLettre:
    VOYELLE = 1
    CONSONNE = 2

vowels = "aeiouy"
# ----------------- French Data ! -------------------

data = {
    'the_noir': ("Thé noir", "90°C", "4 à 5 minutes", Genre.MASCULIN),
    'the_noir_darjeeling_grand_cru': ("Thé noir Darjeeling Grand Cru", "85°C", "3 minutes 45 et 4 minutes maximum", Genre.MASCULIN),
    'the_vert': ("Thé vert","80°C", "1 à 3 minutes", Genre.MASCULIN),
    'the_blanc': ("Thé blanc", "70°C", "5 à 10 minutes", Genre.MASCULIN),
    'the_oolong': ("Thé oolong", "95°C", "5 à 7 minutes", Genre.MASCULIN),
    'rooibos': ("Thé Rooibos", "100°C", "5 minutes", Genre.MASCULIN),
    'infusion': ("Infusion", "100°C", "4 à 7 minutes", Genre.FEMININ),
    'pu_erh': ("Pu Erh", "95°C", "4 à 5 minutes", Genre.MASCULIN),
    'cafe': ("Café", "100°C", "3 minutes", Genre.MASCULIN)
}

ARTICLE_PARTITIF = {
    PremiereLettre.CONSONNE: {
        Genre.FEMININ: "de la ",
        Genre.MASCULIN: "du "
    },
    PremiereLettre.VOYELLE: {
        Genre.FEMININ: "de l'",
        Genre.MASCULIN: "de l'"
    }
}

ARTICLE_DEFINI = {
    PremiereLettre.CONSONNE: {
        Genre.FEMININ: "la ",
        Genre.MASCULIN: "le "
    },
    PremiereLettre.VOYELLE: {
        Genre.FEMININ: "l'",
        Genre.MASCULIN: "l'"
    }
}

SKILL_NAME = "Tasse de thé"
HELP_MESSAGE = "Bonjour, vous pouvez me demander à quelle température ou pendant combien de temps laisser infuser votre thé ou café."
WELCOME_MESSAGE = "Pour quel boisson vous souhaitez connaitre la température ?"
WELCOME_REPROMPT = "Quelle boisson ?"
HELP_REPROMPT = "En quoi puis-je vous aider ?"
STOP_MESSAGE = "Au revoir !"
FALLBACK_MESSAGE = "Malheureusement je peux juste vous dire quelle est la meilleure température pour vos boissons chaudes. Pour quel boissons voulez vous la savoir ?"
FALLBACK_REPROMPT = "En quoi puis-je vous aider ?"
ASKTEMPANDTIME_MESSAGE = "Pour {}{}, il vous faut chauffer de l'eau à {} puis laisser infuser {}."
ASKTEMPANDTIME_CARDTITLE = "Préparation {}{}"
ASKTEMPANDTIME_CARDCONTENT = "La préparation {}{} demande de chauffer de l'eau à {} puis de faire infuser pendant {}."
ASKTEMPANDTIME_NORESPONSE = "Je n'ai pas bien compris, ou bien je ne sais pas encore comment préparer cette boisson. Je note quand même et j'irais faire mes recherches."
ASKTEMPANDTIME_NORECKO = "Je ne crois pas que ce soit le nom d'une boisson, je regarderais quand même de mon côté."
# --------------- App entry point -----------------

def lambda_handler(event, context):
    """  App entry point  """

    print(event)

    if event['session']['new']:
        on_session_started()

    if event['request']['type'] == "LaunchRequest":
        return on_launch(event['request'])
    elif event['request']['type'] == "IntentRequest":
        return on_intent(event['request'], event['session'])
    elif event['request']['type'] == "SessionEndedRequest":
        return on_session_ended()

# --------------- Response handlers -----------------

def on_intent(request, session):
    """ called on receipt of an Intent  """

    intent_name = request['intent']['name']

    # process the intents
    if intent_name == "askTemperatureAndTime":
        return intent_askTemperatureAndTime(request)
    elif intent_name == "AMAZON.HelpIntent":
        return get_help_response()
    elif intent_name == "AMAZON.StopIntent":
        return get_stop_response()
    elif intent_name == "AMAZON.CancelIntent":
        return get_stop_response()
    elif intent_name == "AMAZON.FallbackIntent":
        return get_fallback_response()
    else:
        print("invalid Intent reply with help")
        return get_help_response()

def intent_askTemperatureAndTime(request):
    teaType = request['intent']['slots']['teaType']

    if teaType.get("value"):
        teaType_id = teaType["resolutions"]["resolutionsPerAuthority"][0]["values"][0]['value']['id']
        return get_temptime_response(teaType_id)

    else:
        return response(
            speech_response(
                ASKTEMPANDTIME_NORECKO,
                True
            )
        )

def get_temptime_response(tea):
    """ get and return a random fact """
    if tea in data.keys():
        name, temperature, time, genre = data[tea]

        if name[0].lower() in vowels:
            is_vowel = PremiereLettre.VOYELLE
        else:
            is_vowel = PremiereLettre.CONSONNE

        return response(
            speech_response_with_card(
                ASKTEMPANDTIME_CARDTITLE.format(ARTICLE_PARTITIF[is_vowel][genre], name.lower()),
                ASKTEMPANDTIME_MESSAGE.format(ARTICLE_DEFINI[is_vowel][genre], name, temperature, time),
                ASKTEMPANDTIME_CARDCONTENT.format(ARTICLE_PARTITIF[is_vowel][genre], name.lower(), temperature, time),
                True
            )
        )
    else:
        return response(
            speech_response(
                ASKTEMPANDTIME_NORESPONSE,
                True
            )
        )

def get_help_response():
    """ get and return the help string  """

    speech_message = HELP_MESSAGE
    return response(speech_response_prompt(speech_message,
                                                       speech_message, False))
def get_launch_response():
    """ get and return the help string  """

    return response(speech_response_prompt(WELCOME_MESSAGE, WELCOME_REPROMPT, False))

def get_stop_response():
    """ end the session, user wants to quit the game """

    speech_output = STOP_MESSAGE
    return response(speech_response(speech_output, True))

def get_fallback_response():
    """ end the session, user wants to quit the game """

    speech_output = FALLBACK_MESSAGE
    return response(speech_response(speech_output, False))

def on_session_started():
    """" called when the session starts  """
    #print("on_session_started")

def on_session_ended():
    """ called on session ends """
    #print("on_session_ended")

def on_launch(request):
    """ called on Launch, we reply with a launch message  """

    return get_launch_response()


# --------------- Speech response handlers -----------------

def speech_response(output, endsession):
    """  create a simple json response  """
    return {
        'outputSpeech': {
            'type': 'PlainText',
            'text': output
        },
        'shouldEndSession': endsession
    }

def dialog_response(endsession):
    """  create a simple json response with card """

    return {
        'version': '1.0',
        'response':{
            'directives': [
                {
                    'type': 'Dialog.Delegate'
                }
            ],
            'shouldEndSession': endsession
        }
    }

def speech_response_with_card(title, output, cardcontent, endsession):
    """  create a simple json response with card """

    return {
        'card': {
            'type': 'Simple',
            'title': title,
            'content': cardcontent
        },
        'outputSpeech': {
            'type': 'PlainText',
            'text': output
        },
        'shouldEndSession': endsession
    }

def response_ssml_text_and_prompt(output, endsession, reprompt_text):
    """ create a Ssml response with prompt  """

    return {
        'outputSpeech': {
            'type': 'SSML',
            'ssml': "<speak>" +output +"</speak>"
        },
        'reprompt': {
            'outputSpeech': {
                'type': 'SSML',
                'ssml': "<speak>" +reprompt_text +"</speak>"
            }
        },
        'shouldEndSession': endsession
    }

def speech_response_prompt(output, reprompt_text, endsession):
    """ create a simple json response with a prompt """

    return {
        'outputSpeech': {
            'type': 'PlainText',
            'text': output
        },
        'reprompt': {
            'outputSpeech': {
                'type': 'PlainText',
                'text': reprompt_text
            }
        },
        'shouldEndSession': endsession
    }

def response(speech_message):
    """ create a simple json response  """
    return {
        'version': '1.0',
        'response': speech_message
    }