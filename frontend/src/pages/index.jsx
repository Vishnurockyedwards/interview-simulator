import { Link } from 'react-router-dom';
import {
  Brain,
  Mic,
  BarChart3,
  Sparkles,
  ArrowRight,
  Star,
  Zap,
  Shield,
  Target,
  Bot,
  Waves,
  ChevronRight,
} from 'lucide-react';
import Button from '../components/common/Button';
import { useAuth } from '../hooks/useAuth';

const features = [
  {
    icon: Bot,
    title: 'AI-Generated Questions',
    description: 'Dynamic, role-specific questions at your target difficulty — generated in real time by frontier LLMs.',
    glow: 'from-violet-500/40 via-fuchsia-500/30 to-transparent',
    ring: 'from-violet-500 to-fuchsia-500',
  },
  {
    icon: Mic,
    title: 'Voice-First Practice',
    description: 'Speak your answers naturally. We transcribe, analyze pacing, and score confidence from tone.',
    glow: 'from-cyan-500/40 via-blue-500/30 to-transparent',
    ring: 'from-cyan-500 to-blue-500',
  },
  {
    icon: Target,
    title: '3-Axis Scoring',
    description: 'Technical accuracy, communication quality, confidence — weighted into a single actionable score.',
    glow: 'from-amber-500/40 via-orange-500/30 to-transparent',
    ring: 'from-amber-500 to-orange-500',
  },
  {
    icon: BarChart3,
    title: 'Performance Analytics',
    description: 'Trendlines, weak-topic detection, and a personalized study plan — all in one dashboard.',
    glow: 'from-emerald-500/40 via-green-500/30 to-transparent',
    ring: 'from-emerald-500 to-green-500',
  },
  {
    icon: Shield,
    title: 'Private by Default',
    description: 'Your answers and recordings never leave your account. Encrypted at rest and in transit.',
    glow: 'from-pink-500/40 via-rose-500/30 to-transparent',
    ring: 'from-pink-500 to-rose-500',
  },
  {
    icon: Zap,
    title: 'Instant Feedback',
    description: 'Sub-second evaluation. Get strengths, weaknesses, and concrete action items after every answer.',
    glow: 'from-lime-500/40 via-green-400/30 to-transparent',
    ring: 'from-lime-500 to-green-400',
  },
];

const stats = [
  { value: '10K+', label: 'Interviews Run' },
  { value: '95%', label: 'Satisfaction' },
  { value: '12+', label: 'Role Tracks' },
  { value: '40%', label: 'Avg. Lift' },
];

const testimonials = [
  { name: 'Sarah Chen', role: 'SWE @ Google', text: 'The feedback loop was unreal — I fixed my rambling in a week. Nailed the onsite.', rating: 5 },
  { name: 'James Wilson', role: 'PM @ Meta', text: 'Voice mode feels exactly like a real interview. My pacing and confidence got sharper fast.', rating: 5 },
  { name: 'Priya Patel', role: 'DS @ Amazon', text: 'Went from 60% to 90% in two weeks. The weak-area detector is genuinely magic.', rating: 5 },
];

const logoRow = ['Google', 'Meta', 'Amazon', 'Microsoft', 'Stripe', 'Apple', 'Netflix', 'Uber'];

export default function LandingPage() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="overflow-x-hidden">
      {/* HERO */}
      <section className="relative">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-24 pb-20 sm:pt-32 sm:pb-32">
          <div className="text-center max-w-5xl mx-auto">
            <div className="inline-flex items-center gap-2 pl-2 pr-4 py-1.5 rounded-full bg-white/5 border border-white/10 backdrop-blur-md animate-fade-in">
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-gradient-to-r from-violet-500 to-fuchsia-500 text-[10px] font-bold text-white uppercase tracking-wider">
                <Sparkles className="w-3 h-3" /> New
              </span>
              <span className="text-sm text-slate-300">Powered by Gemini 2.5 & GPT-4o</span>
            </div>

            <h1 className="mt-8 text-5xl sm:text-7xl lg:text-8xl font-display font-bold tracking-tight leading-[0.95] animate-slide-up">
              <span className="block text-white">Interview like</span>
              <span className="block gradient-text text-shadow-glow">it's already Monday.</span>
            </h1>

            <p className="mt-8 text-lg sm:text-xl text-slate-300 max-w-2xl mx-auto leading-relaxed animate-fade-in animate-delay-200">
              Live AI interviewer. Voice or text. Brutal, actionable feedback on every answer.
              Ship confidence before the real recruiter calls.
            </p>

            <div className="mt-12 flex flex-col sm:flex-row items-center justify-center gap-4 animate-fade-in animate-delay-300">
              <Link to={isAuthenticated ? '/interview' : '/signup'}>
                <Button size="xl" className="group">
                  Start Practicing Free
                  <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </Button>
              </Link>
              <Link to={isAuthenticated ? '/dashboard' : '/login'}>
                <Button variant="secondary" size="xl">
                  {isAuthenticated ? 'Open Dashboard' : 'I have an account'}
                </Button>
              </Link>
            </div>

            <div className="mt-12 flex items-center justify-center gap-3 text-sm text-slate-400 animate-fade-in animate-delay-400">
              <div className="flex -space-x-3">
                {['A', 'B', 'C', 'D', 'E'].map((c, i) => (
                  <div
                    key={c}
                    className={`w-9 h-9 rounded-full border-2 border-ink-950 flex items-center justify-center text-white text-xs font-bold bg-gradient-to-br ${
                      ['from-violet-500 to-fuchsia-500','from-cyan-500 to-blue-500','from-amber-500 to-orange-500','from-pink-500 to-rose-500','from-emerald-500 to-green-500'][i]
                    }`}
                  >
                    {c}
                  </div>
                ))}
              </div>
              <div className="flex flex-col items-start">
                <div className="flex items-center gap-1">
                  {Array.from({ length: 5 }).map((_, i) => (
                    <Star key={i} className="w-3.5 h-3.5 fill-amber-400 text-amber-400" />
                  ))}
                  <span className="ml-1 text-white font-semibold">4.9</span>
                </div>
                <span className="text-xs">Trusted by 10,000+ candidates</span>
              </div>
            </div>
          </div>

          {/* Floating mock UI */}
          <div className="mt-20 relative max-w-5xl mx-auto animate-scale-in animate-delay-500">
            <div className="absolute -inset-6 bg-gradient-to-r from-violet-500/30 via-fuchsia-500/20 to-cyan-500/30 blur-3xl rounded-[3rem] opacity-70" />
            <div className="relative surface glow-border p-1.5 rounded-[2rem]">
              <div className="rounded-[1.7rem] overflow-hidden bg-gradient-to-b from-ink-900 to-ink-950 p-6 sm:p-10">
                <div className="flex items-center gap-2 mb-6">
                  <div className="w-3 h-3 rounded-full bg-rose-500/80" />
                  <div className="w-3 h-3 rounded-full bg-amber-400/80" />
                  <div className="w-3 h-3 rounded-full bg-emerald-400/80" />
                  <div className="ml-4 text-xs text-slate-400 font-mono">interview.ai / live session</div>
                </div>
                <div className="grid md:grid-cols-[1fr_auto] gap-6 items-start">
                  <div>
                    <div className="pill mb-4">
                      <Bot className="w-3 h-3 text-violet-400" />
                      AI Interviewer
                    </div>
                    <p className="text-xl sm:text-2xl font-display text-white leading-relaxed">
                      "Walk me through how you'd design a rate-limiter that works across a distributed fleet. Focus on trade-offs."
                    </p>
                    <div className="mt-6 p-4 rounded-2xl bg-white/5 border border-white/10">
                      <div className="flex items-center gap-2 mb-2">
                        <div className="flex gap-1 items-end h-6">
                          {[1,2,3,4,5,6,7,8].map((i) => (
                            <span key={i} className="waveform-bar" style={{ animationDelay: `${i*0.08}s` }} />
                          ))}
                        </div>
                        <span className="text-xs text-slate-400 font-mono">0:42 · recording</span>
                      </div>
                      <p className="text-sm text-slate-300">I'd start with a token-bucket per user keyed in Redis, then shard by consistent hashing...</p>
                    </div>
                  </div>
                  <div className="md:w-64 space-y-3">
                    {[
                      { label: 'Technical', value: 92, color: 'from-violet-500 to-fuchsia-500' },
                      { label: 'Clarity', value: 86, color: 'from-cyan-500 to-blue-500' },
                      { label: 'Confidence', value: 79, color: 'from-amber-500 to-orange-500' },
                    ].map((s) => (
                      <div key={s.label} className="p-3 rounded-xl bg-white/5 border border-white/10">
                        <div className="flex items-center justify-between mb-1.5">
                          <span className="text-xs text-slate-400">{s.label}</span>
                          <span className="text-sm font-bold text-white">{s.value}</span>
                        </div>
                        <div className="h-1.5 bg-white/10 rounded-full overflow-hidden">
                          <div className={`h-full bg-gradient-to-r ${s.color} rounded-full`} style={{ width: `${s.value}%` }} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* LOGO MARQUEE */}
      <section className="py-8 border-y border-white/5 relative overflow-hidden">
        <p className="text-center text-xs uppercase tracking-[0.3em] text-slate-500 mb-6">
          Our candidates land at
        </p>
        <div className="flex gap-16 animate-marquee whitespace-nowrap">
          {[...logoRow, ...logoRow].map((name, i) => (
            <span key={i} className="text-2xl sm:text-3xl font-display font-bold text-slate-600 hover:text-white transition-colors">
              {name}
            </span>
          ))}
        </div>
      </section>

      {/* STATS */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {stats.map((stat, i) => (
              <div
                key={i}
                className="surface p-6 text-center card-hover group"
              >
                <p className="text-4xl sm:text-5xl font-display font-bold gradient-text">{stat.value}</p>
                <p className="mt-2 text-sm text-slate-400">{stat.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* FEATURES */}
      <section id="features" className="py-24 relative">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16 max-w-2xl mx-auto">
            <span className="pill">Features</span>
            <h2 className="mt-4 text-4xl sm:text-5xl font-display font-bold text-white">
              Everything you need to <span className="gradient-text">crack the loop</span>
            </h2>
            <p className="mt-5 text-lg text-slate-400">
              A complete interview-prep engine — not just a chatbot with a timer.
            </p>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((f, i) => {
              const Icon = f.icon;
              return (
                <div key={i} className="group relative surface p-6 card-hover overflow-hidden">
                  <div className={`absolute -top-12 -right-12 w-40 h-40 rounded-full bg-gradient-to-br ${f.glow} blur-2xl opacity-60 group-hover:opacity-100 transition-opacity duration-500`} />
                  <div className="relative">
                    <div className={`inline-flex w-12 h-12 rounded-xl bg-gradient-to-br ${f.ring} items-center justify-center shadow-lg mb-5 group-hover:scale-110 transition-transform`}>
                      <Icon className="w-6 h-6 text-white" />
                    </div>
                    <h3 className="text-xl font-display font-semibold text-white mb-2">{f.title}</h3>
                    <p className="text-sm text-slate-400 leading-relaxed">{f.description}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* HOW IT WORKS */}
      <section id="how" className="py-24 relative">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <span className="pill">Flow</span>
            <h2 className="mt-4 text-4xl sm:text-5xl font-display font-bold text-white">
              Three steps to <span className="gradient-text">interview-ready</span>
            </h2>
          </div>

          <div className="grid md:grid-cols-3 gap-6 relative">
            {/* Connector line */}
            <div className="hidden md:block absolute top-10 left-[16%] right-[16%] h-px bg-gradient-to-r from-transparent via-violet-500/50 to-transparent" />

            {[
              { step: '01', title: 'Pick your track', desc: 'Choose role, difficulty, and question count. Everything is tuned to your target.', icon: Target },
              { step: '02', title: 'Answer live', desc: 'Speak or type. The AI reacts in real time with follow-ups and clarifications.', icon: Waves },
              { step: '03', title: 'See the report', desc: 'Detailed scores, per-answer breakdowns, and a custom study plan appear instantly.', icon: BarChart3 },
            ].map((item, i) => {
              const Icon = item.icon;
              return (
                <div key={i} className="relative surface p-8 text-center card-hover">
                  <div className="w-20 h-20 mx-auto mb-6 relative">
                    <div className="absolute inset-0 rounded-full bg-gradient-to-br from-violet-500 to-cyan-400 blur-lg opacity-50 animate-pulse" />
                    <div className="relative w-full h-full rounded-full bg-gradient-to-br from-violet-500 via-fuchsia-500 to-cyan-400 flex items-center justify-center">
                      <Icon className="w-8 h-8 text-white" />
                    </div>
                  </div>
                  <div className="text-xs font-mono text-violet-400 mb-2 tracking-widest">{item.step}</div>
                  <h3 className="text-xl font-display font-semibold text-white mb-2">{item.title}</h3>
                  <p className="text-sm text-slate-400">{item.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* TESTIMONIALS */}
      <section id="testimonials" className="py-24">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <span className="pill">Testimonials</span>
            <h2 className="mt-4 text-4xl sm:text-5xl font-display font-bold text-white">
              Candidates, <span className="gradient-text">converted</span>
            </h2>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            {testimonials.map((t, i) => (
              <div key={i} className="surface p-8 card-hover group relative overflow-hidden">
                <div className="absolute -top-16 -right-16 w-40 h-40 rounded-full bg-violet-500/20 blur-3xl opacity-0 group-hover:opacity-100 transition-opacity" />
                <div className="relative">
                  <div className="flex gap-0.5 mb-4">
                    {Array.from({ length: t.rating }).map((_, j) => (
                      <Star key={j} className="w-4 h-4 fill-amber-400 text-amber-400" />
                    ))}
                  </div>
                  <p className="text-slate-200 leading-relaxed mb-6 text-[15px]">
                    &ldquo;{t.text}&rdquo;
                  </p>
                  <div className="flex items-center gap-3 pt-4 border-t border-white/10">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-br from-violet-500 to-cyan-400 flex items-center justify-center text-white font-bold">
                      {t.name.charAt(0)}
                    </div>
                    <div>
                      <p className="font-semibold text-white text-sm">{t.name}</p>
                      <p className="text-xs text-slate-400">{t.role}</p>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="relative overflow-hidden rounded-[2.5rem] p-12 sm:p-20 text-center">
            <div className="absolute inset-0 bg-gradient-to-br from-violet-600 via-fuchsia-600 to-cyan-600 animate-gradient-shift bg-[length:200%_200%]" />
            <div className="absolute inset-0 bg-grid opacity-30" />
            <div className="absolute -top-20 -left-20 w-80 h-80 rounded-full bg-white/20 blur-3xl animate-float" />
            <div className="absolute -bottom-20 -right-20 w-96 h-96 rounded-full bg-cyan-300/20 blur-3xl animate-float-slow" />

            <div className="relative">
              <h2 className="text-4xl sm:text-6xl font-display font-bold text-white mb-6 tracking-tight">
                Your next offer starts here.
              </h2>
              <p className="text-lg text-white/80 mb-10 max-w-xl mx-auto">
                Join thousands who moved from "hope this goes well" to "I knew I had it."
              </p>
              <Link to={isAuthenticated ? '/interview' : '/signup'}>
                <Button size="xl" variant="secondary" className="!bg-white !text-ink-950 hover:!bg-slate-100 !border-0 shadow-2xl">
                  <Sparkles className="w-4 h-4" />
                  Start Free — No Card Required
                  <ChevronRight className="w-4 h-4" />
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* FOOTER */}
      <footer className="border-t border-white/10 py-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-gradient-to-br from-violet-500 to-cyan-400">
              <Sparkles className="w-4 h-4 text-white" />
            </div>
            <span className="font-display font-bold gradient-text-static">InterviewAI</span>
          </div>
          <p className="text-sm text-slate-500">© 2026 InterviewAI · Built to help you land the job.</p>
        </div>
      </footer>
    </div>
  );
}
