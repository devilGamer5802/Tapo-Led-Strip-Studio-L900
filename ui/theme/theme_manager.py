class ThemeManager:
    THEMES = {
        "True Black": {
            "bg": "#000000", "sidebar": "#09090B", "card": "#121214", 
            "accent": "#10B981", "accent_hover": "#059669", 
            "text": "#FFFFFF", "text_muted": "#A1A1AA", 
            "input": "#18181B", "input_border": "#27272A", "input_hover": "#3F3F46",
            "danger": "#EF4444", "danger_hover": "#DC2626",
            "success": "#10B981", "success_hover": "#059669",
            "mode": "dark",
            "btn_text_on_primary": "#000000"
        },
        "Midnight Blue": {
            "bg": "#020617", "sidebar": "#0F172A", "card": "#1E293B", 
            "accent": "#38BDF8", "accent_hover": "#0284C7", 
            "text": "#F8FAFC", "text_muted": "#94A3B8", 
            "input": "#0F172A", "input_border": "#334155", "input_hover": "#475569",
            "danger": "#F43F5E", "danger_hover": "#E11D48",
            "success": "#34D399", "success_hover": "#059669",
            "mode": "dark",
            "btn_text_on_primary": "#000000"
        },
        "Forest Night": {
            "bg": "#022C22", "sidebar": "#064E3B", "card": "#065F46", 
            "accent": "#34D399", "accent_hover": "#059669", 
            "text": "#ECFDF5", "text_muted": "#A7F3D0", 
            "input": "#064E3B", "input_border": "#047857", "input_hover": "#059669",
            "danger": "#EF4444", "danger_hover": "#DC2626",
            "success": "#34D399", "success_hover": "#059669",
            "mode": "dark",
            "btn_text_on_primary": "#000000"
        },
        "Deep Purple": {
            "bg": "#1E1B4B", "sidebar": "#2E1065", "card": "#3B0764", 
            "accent": "#A78BFA", "accent_hover": "#7C3AED", 
            "text": "#F5F3FF", "text_muted": "#C4B5FD", 
            "input": "#2E1065", "input_border": "#581C87", "input_hover": "#7E22CE",
            "danger": "#F43F5E", "danger_hover": "#E11D48",
            "success": "#34D399", "success_hover": "#059669",
            "mode": "dark",
            "btn_text_on_primary": "#000000"
        },
        "Light Clean": {
            "bg": "#F8FAFC", "sidebar": "#E2E8F0", "card": "#FFFFFF", 
            "accent": "#0EA5E9", "accent_hover": "#0284C7", 
            "text": "#0F172A", "text_muted": "#475569", 
            "input": "#F1F5F9", "input_border": "#CBD5E1", "input_hover": "#94A3B8",
            "danger": "#EF4444", "danger_hover": "#DC2626",
            "success": "#10B981", "success_hover": "#059669",
            "mode": "light",
            "btn_text_on_primary": "#FFFFFF"
        },
        "Warm Sand": {
            "bg": "#FFFBEB", "sidebar": "#F3F4F6", "card": "#FFFFFF", 
            "accent": "#D97706", "accent_hover": "#B45309", 
            "text": "#1F2937", "text_muted": "#6B7280", 
            "input": "#F9FAFB", "input_border": "#E5E7EB", "input_hover": "#D1D5DB",
            "danger": "#DC2626", "danger_hover": "#B91C1C",
            "success": "#10B981", "success_hover": "#059669",
            "mode": "light",
            "btn_text_on_primary": "#FFFFFF"
        }
    }

    @staticmethod
    def get_theme(theme_name):
        return ThemeManager.THEMES.get(theme_name, ThemeManager.THEMES["True Black"])

