/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    screens: {
      // Mobile-first breakpoints
      'sm': '640px',   // Small devices (landscape phones)
      'md': '768px',   // Medium devices (tablets)
      'lg': '1024px',  // Large devices (desktops)
      'xl': '1280px',  // Extra large devices
      '2xl': '1536px', // 2X Extra large devices
    },
    extend: {
      colors: {
        // Light mode colors
        light: {
          bg: '#FFFFFF',
          surface: '#F8F9FA',
          primary: '#3B82F6',
          secondary: '#6B7280',
          urgent: '#EF4444',
          success: '#10B981',
          text: '#1F2937',
          'text-secondary': '#6B7280',
        },
        // Dark mode colors
        dark: {
          bg: '#111827',
          surface: '#1F2937',
          primary: '#60A5FA',
          secondary: '#9CA3AF',
          urgent: '#F87171',
          success: '#34D399',
          text: '#F9FAFB',
          'text-secondary': '#D1D5DB',
        },
        gray: {
          750: '#2D3748',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      spacing: {
        'container': '24px',
        'card': '16px',
      },
      borderRadius: {
        'card': '8px',
        'button': '4px',
      },
      boxShadow: {
        'card': '0 1px 3px rgba(0,0,0,0.1)',
        'card-hover': '0 4px 12px rgba(0,0,0,0.15)',
        'button': '0 1px 2px rgba(0,0,0,0.05)',
        'button-hover': '0 2px 4px rgba(0,0,0,0.1)',
      },
      transitionDuration: {
        'default': '200ms',
        '300': '300ms',
      },
      animation: {
        'spin': 'spin 1s linear infinite',
        'pulse': 'pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'fadeIn': 'fadeIn 0.3s ease-in-out',
        'slideDown': 'slideDown 0.3s ease-in-out',
        'scaleIn': 'scaleIn 0.2s ease-in-out',
        'shimmer': 'shimmer 2s linear infinite',
      },
      keyframes: {
        spin: {
          from: { transform: 'rotate(0deg)' },
          to: { transform: 'rotate(360deg)' },
        },
        pulse: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.5' },
        },
        fadeIn: {
          from: { opacity: '0', transform: 'translateY(10px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        slideDown: {
          from: { maxHeight: '0', opacity: '0' },
          to: { maxHeight: '2000px', opacity: '1' },
        },
        scaleIn: {
          from: { transform: 'scale(0.95)', opacity: '0' },
          to: { transform: 'scale(1)', opacity: '1' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-1000px 0' },
          '100%': { backgroundPosition: '1000px 0' },
        },
      },
    },
  },
  plugins: [],
}
