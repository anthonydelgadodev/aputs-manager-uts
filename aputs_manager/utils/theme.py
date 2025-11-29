class Theme:
    LIGHT = {
        'bg_primary': '#ffffff',
        'bg_secondary': '#f8f9fa',
        'bg_hover': '#e9ecef',
        'text_primary': '#212529',
        'text_secondary': '#6c757d',
        'accent': '#0d6efd',
        'accent_hover': '#0b5ed7',
        'success': '#198754',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'border': '#dee2e6',
        'card_bg': '#ffffff',
        'input_bg': '#ffffff'
    }

    DARK = {
        'bg_primary': '#1a1a1a',
        'bg_secondary': '#2d2d2d',
        'bg_hover': '#3a3a3a',
        'text_primary': '#e9ecef',
        'text_secondary': '#adb5bd',
        'accent': '#4a9eff',
        'accent_hover': '#357abd',
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'border': '#495057',
        'card_bg': '#2d2d2d',
        'input_bg': '#343a40'
    }

    @staticmethod
    def get_theme(theme_name='light'):
        return Theme.DARK if theme_name == 'dark' else Theme.LIGHT
