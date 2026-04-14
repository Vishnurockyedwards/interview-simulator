export default function Loader({ size = 'md', text = '' }) {
  const sizeClasses = {
    sm: 'w-8 h-8',
    md: 'w-14 h-14',
    lg: 'w-20 h-20',
  };

  return (
    <div className="flex flex-col items-center justify-center gap-5 py-12">
      <div className={`relative ${sizeClasses[size] || sizeClasses.md}`}>
        <div className="absolute inset-0 rounded-full bg-gradient-to-tr from-violet-500 via-fuchsia-500 to-cyan-400 animate-spin-slow blur-sm opacity-70" />
        <div className="absolute inset-[3px] rounded-full bg-ink-950" />
        <div className="absolute inset-0 rounded-full border-2 border-transparent border-t-violet-400 border-r-cyan-400 animate-spin" />
        <div className="absolute inset-3 rounded-full bg-gradient-to-tr from-violet-500 to-cyan-400 opacity-20 animate-pulse" />
      </div>
      {text && (
        <p className="text-sm font-medium text-slate-300 tracking-wide animate-pulse">
          {text}
        </p>
      )}
    </div>
  );
}
