/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            // Breakpoints for responsive design
            screens: {
                'xs': '320px',
                'sm': '640px',
                'md': '768px',
                'lg': '1024px',
                'xl': '1280px',
                '2xl': '1536px',
            },
            // Color palette
            colors: {
                primary: {
                    DEFAULT: '#3B82F6',
                    dark: '#1E40AF',
                    light: '#DBEAFE',
                },
                success: {
                    DEFAULT: '#10B981',
                    dark: '#059669',
                },
                warning: {
                    DEFAULT: '#F59E0B',
                },
                error: {
                    DEFAULT: '#EF4444',
                },
                info: {
                    DEFAULT: '#06B6D4',
                },
                neutral: {
                    background: '#F9FAFB',
                    surface: '#FFFFFF',
                    border: '#E5E7EB',
                    'text-primary': '#111827',
                    'text-secondary': '#6B7280',
                },
                confidence: {
                    high: '#10B981',
                    medium: '#F59E0B',
                    low: '#EF4444',
                },
            },
            // Typography
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
                mono: ['Fira Code', 'monospace'],
            },
            fontSize: {
                'h1': ['2.5rem', { lineHeight: '1.2', fontWeight: '700' }],
                'h2': ['2rem', { lineHeight: '1.3', fontWeight: '600' }],
                'h3': ['1.5rem', { lineHeight: '1.4', fontWeight: '600' }],
                'body': ['1rem', { lineHeight: '1.5', fontWeight: '400' }],
                'small': ['0.875rem', { lineHeight: '1.5', fontWeight: '400' }],
                'tiny': ['0.75rem', { lineHeight: '1.5', fontWeight: '400' }],
            },
            // Spacing system (4px base unit)
            spacing: {
                'xs': '4px',
                'sm': '8px',
                'md': '16px',
                'lg': '24px',
                'xl': '32px',
                '2xl': '48px',
                '3xl': '64px',
            },
            // Shadows and elevation
            boxShadow: {
                'small': '0 1px 2px rgba(0, 0, 0, 0.05)',
                'medium': '0 4px 6px rgba(0, 0, 0, 0.1)',
                'large': '0 10px 15px rgba(0, 0, 0, 0.1)',
                'xl': '0 20px 25px rgba(0, 0, 0, 0.15)',
            },
            // Gradients
            backgroundImage: {
                'gradient-primary': 'linear-gradient(135deg, #3B82F6 0%, #1E40AF 100%)',
                'gradient-success': 'linear-gradient(135deg, #10B981 0%, #059669 100%)',
                'gradient-background': 'linear-gradient(180deg, #F9FAFB 0%, #FFFFFF 100%)',
            },
            // Border radius
            borderRadius: {
                'small': '4px',
                'medium': '8px',
                'large': '12px',
                'xl': '16px',
                'full': '9999px',
            },
            // Animation timing functions
            transitionTimingFunction: {
                'ease-out-custom': 'cubic-bezier(0.0, 0.0, 0.2, 1)',
                'ease-in-custom': 'cubic-bezier(0.4, 0.0, 1, 1)',
                'ease-in-out-custom': 'cubic-bezier(0.4, 0.0, 0.2, 1)',
            },
            // Animation durations
            transitionDuration: {
                'fast': '150ms',
                'normal': '300ms',
                'slow': '500ms',
            },
            // Backdrop effects
            backdropBlur: {
                'custom': '8px',
            },
            // Touch targets
            minHeight: {
                'touch': '44px',
            },
            minWidth: {
                'touch': '44px',
            },
            // Keyframe animations
            keyframes: {
                'fade-in': {
                    '0%': { opacity: '0' },
                    '100%': { opacity: '1' },
                },
                'slide-up': {
                    '0%': { transform: 'translateY(20px)', opacity: '0' },
                    '100%': { transform: 'translateY(0)', opacity: '1' },
                },
                'slide-up-large': {
                    '0%': { transform: 'translateY(30px)', opacity: '0' },
                    '100%': { transform: 'translateY(0)', opacity: '1' },
                },
                'shake': {
                    '0%, 100%': { transform: 'translateX(0)' },
                    '25%': { transform: 'translateX(-10px)' },
                    '75%': { transform: 'translateX(10px)' },
                },
                'pulse-scale': {
                    '0%, 100%': { transform: 'scale(1)' },
                    '50%': { transform: 'scale(1.05)' },
                },
            },
            animation: {
                'fade-in': 'fade-in 300ms ease-out-custom',
                'slide-up': 'slide-up 300ms ease-out-custom',
                'slide-up-large': 'slide-up-large 400ms ease-out-custom',
                'shake': 'shake 500ms ease-in-out-custom',
                'pulse-scale': 'pulse-scale 1s ease-in-out-custom infinite',
            },
        },
    },
    plugins: [],
}
