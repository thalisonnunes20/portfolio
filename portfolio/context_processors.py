from .i18n import UI_STRINGS, get_current_lang


def site_language(request) -> dict:
    """Disponibiliza o idioma ativo e textos de interface em todos os templates."""
    lang = get_current_lang(request)
    return {
        'lang': lang,
        'is_en': lang == 'en',
        'ui': UI_STRINGS[lang],
        'js_i18n': UI_STRINGS[lang]['js'],
    }

