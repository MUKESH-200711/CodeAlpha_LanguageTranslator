from deep_translator import GoogleTranslator


def translate(text, source_lang, target_lang):
    result = GoogleTranslator(source=source_lang, target=target_lang).translate(text)
    return result
