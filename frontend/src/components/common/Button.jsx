import { Loader2 } from 'lucide-react';

const variants = {
  primary:
    'text-white bg-gradient-to-r from-violet-500 via-fuchsia-500 to-pink-500 bg-[length:200%_200%] animate-gradient-shift shadow-glow hover:shadow-glow-lg hover:scale-[1.02]',
  secondary:
    'text-slate-100 bg-white/5 border border-white/10 backdrop-blur hover:bg-white/10 hover:border-white/25',
  outline:
    'text-slate-100 bg-transparent border border-violet-400/50 hover:bg-violet-500/10 hover:border-violet-400',
  danger:
    'text-white bg-gradient-to-r from-rose-600 to-red-600 shadow-[0_0_40px_-8px_rgba(244,63,94,0.55)] hover:shadow-[0_0_60px_-8px_rgba(244,63,94,0.75)]',
  ghost:
    'text-slate-300 bg-transparent hover:bg-white/5',
};

const sizes = {
  sm: 'px-3.5 py-2 text-xs rounded-lg',
  md: 'px-5 py-2.5 text-sm rounded-xl',
  lg: 'px-8 py-3.5 text-base rounded-xl',
  xl: 'px-10 py-4 text-base rounded-2xl',
};

export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled = false,
  className = '',
  ...props
}) {
  return (
    <button
      className={`
        relative inline-flex items-center justify-center gap-2 font-semibold
        transition-all duration-300 focus:outline-none focus:ring-2
        focus:ring-primary-500/40 focus:ring-offset-2 focus:ring-offset-ink-950
        disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100
        ${variants[variant] || variants.primary}
        ${sizes[size] || sizes.md}
        ${className}
      `}
      disabled={disabled || loading}
      {...props}
    >
      {loading && <Loader2 className="w-4 h-4 animate-spin" />}
      {children}
    </button>
  );
}
