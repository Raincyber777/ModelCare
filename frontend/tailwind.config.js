/** @type {import('tailwindcss').Config} */
const rgb = (name) => `rgb(var(--${name}) / <alpha-value>)`

export default {
  content: ['./index.html', './src/**/*.{vue,ts}'],
  theme: {
    extend: {
      colors: {
        canvas: rgb('canvas'),
        inset: rgb('inset'),
        surface: {
          DEFAULT: rgb('surface'),
          muted: rgb('surface-muted'),
          inset: rgb('inset'),
        },
        line: {
          DEFAULT: rgb('line'),
          strong: rgb('line-strong'),
        },
        ink: {
          900: rgb('ink-900'),
          800: rgb('ink-800'),
          700: rgb('ink-700'),
          600: rgb('ink-600'),
          500: rgb('ink-500'),
          400: rgb('ink-400'),
          300: rgb('ink-300'),
        },
        brand: {
          900: rgb('brand-900'),
          800: rgb('brand-800'),
          700: rgb('brand-700'),
          600: rgb('brand-600'),
          500: rgb('brand-500'),
          300: rgb('brand-300'),
          100: rgb('brand-100'),
          50: rgb('brand-50'),
        },
        teal: {
          600: rgb('teal-600'),
          500: rgb('teal-500'),
          300: rgb('teal-300'),
          100: rgb('teal-100'),
        },
        ok: {
          600: rgb('ok-600'),
          500: rgb('ok-500'),
          300: rgb('ok-300'),
          100: rgb('ok-100'),
        },
        warn: {
          600: rgb('warn-600'),
          500: rgb('warn-500'),
          300: rgb('warn-300'),
          100: rgb('warn-100'),
        },
        danger: {
          600: rgb('danger-600'),
          500: rgb('danger-500'),
          300: rgb('danger-300'),
          100: rgb('danger-100'),
        },
        idle: {
          500: rgb('idle-500'),
          100: rgb('idle-100'),
        },
        shell: {
          900: rgb('shell-900'),
          800: rgb('shell-800'),
          700: rgb('shell-700'),
          line: rgb('shell-line'),
          ink: rgb('shell-ink'),
          dim: rgb('shell-ink-dim'),
        },
      },
      fontFamily: {
        sans: ['var(--font-sans)'],
        serif: ['var(--font-serif)'],
        mono: ['var(--font-mono)'],
      },
      fontSize: {
        micro: ['11px', { lineHeight: '16px', letterSpacing: '0.06em' }],
        xs: ['12px', { lineHeight: '18px' }],
        sm: ['13px', { lineHeight: '20px' }],
        base: ['14px', { lineHeight: '22px' }],
        md: ['15px', { lineHeight: '24px' }],
        lg: ['17px', { lineHeight: '26px' }],
        xl: ['20px', { lineHeight: '28px' }],
        '2xl': ['24px', { lineHeight: '32px' }],
        '3xl': ['30px', { lineHeight: '38px' }],
        '4xl': ['38px', { lineHeight: '44px' }],
      },
      borderRadius: {
        xs: '4px',
        sm: '8px',
        md: '12px',
        lg: '16px',
        xl: '22px',
        pill: '999px',
      },
      boxShadow: {
        xs: 'var(--shadow-xs)',
        sm: 'var(--shadow-sm)',
        md: 'var(--shadow-md)',
        lg: 'var(--shadow-lg)',
      },
      transitionTimingFunction: {
        out: 'cubic-bezier(.22,.61,.36,1)',
        'in-out': 'cubic-bezier(.4,0,.2,1)',
      },
      spacing: {
        4.5: '18px',
        18: '72px',
        22: '88px',
      },
      keyframes: {
        'fade-up': {
          from: { opacity: '0', transform: 'translateY(10px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        'fade-in': {
          from: { opacity: '0' },
          to: { opacity: '1' },
        },
        'pulse-dot': {
          '0%,100%': { opacity: '1', transform: 'scale(1)' },
          '50%': { opacity: '.45', transform: 'scale(.82)' },
        },
        'scan-line': {
          '0%': { transform: 'translateY(-12%)' },
          '100%': { transform: 'translateY(112%)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-220% 0' },
          '100%': { backgroundPosition: '220% 0' },
        },
        'draw-line': {
          from: { strokeDashoffset: '240' },
          to: { strokeDashoffset: '0' },
        },
      },
      animation: {
        'fade-up': 'fade-up .42s cubic-bezier(.22,.61,.36,1) both',
        'fade-in': 'fade-in .32s cubic-bezier(.22,.61,.36,1) both',
        'pulse-dot': 'pulse-dot 2.4s ease-in-out infinite',
        'scan-line': 'scan-line 6.5s linear infinite',
        shimmer: 'shimmer 1.8s linear infinite',
        'draw-line': 'draw-line 1.4s cubic-bezier(.22,.61,.36,1) both',
      },
    },
  },
  plugins: [],
}
