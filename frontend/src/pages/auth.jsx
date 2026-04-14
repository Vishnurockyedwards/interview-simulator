import { useLocation } from 'react-router-dom';
import { Sparkles, Bot, Mic, BarChart3, Shield } from 'lucide-react';
import Login from '../components/auth/Login';
import Signup from '../components/auth/Signup';

export default function AuthPage() {
  const location = useLocation();
  const isLogin = location.pathname === '/login';

  return (
    <div className="min-h-[calc(100vh-5rem)] flex items-stretch">
      {/* Left panel */}
      <div className="hidden lg:flex lg:w-1/2 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-violet-600 via-fuchsia-600 to-cyan-600 animate-gradient-shift bg-[length:200%_200%]" />
        <div className="absolute inset-0 bg-grid opacity-30" />
        <div className="absolute -top-40 -left-40 w-96 h-96 rounded-full bg-white/20 blur-3xl animate-float" />
        <div className="absolute -bottom-32 -right-20 w-96 h-96 rounded-full bg-cyan-300/30 blur-3xl animate-float-slow" />

        <div className="relative flex flex-col justify-between w-full p-14">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-white/20 backdrop-blur-md">
              <Sparkles className="w-6 h-6 text-white" />
            </div>
            <span className="text-xl font-display font-bold text-white">InterviewAI</span>
          </div>

          <div className="animate-slide-up">
            <h2 className="text-5xl font-display font-bold text-white leading-tight tracking-tight">
              Land the offer.<br />
              <span className="text-white/70">Not just the interview.</span>
            </h2>
            <p className="mt-6 text-white/80 text-lg max-w-md leading-relaxed">
              Live AI interviewer, real-time evaluation, and a personalized study plan — in one place.
            </p>

            <div className="mt-10 space-y-3">
              {[
                { icon: Bot,      text: 'Questions tailored to your role & level' },
                { icon: Mic,      text: 'Voice mode with pacing & confidence analysis' },
                { icon: BarChart3,text: 'Weekly analytics and weak-area detection' },
                { icon: Shield,   text: 'Encrypted end-to-end. Private by default.' },
              ].map(({ icon: Icon, text }, i) => (
                <div key={i} className="flex items-center gap-3 text-white/90">
                  <div className="w-9 h-9 rounded-xl bg-white/15 backdrop-blur flex items-center justify-center">
                    <Icon className="w-4 h-4 text-white" />
                  </div>
                  <span className="text-sm">{text}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-8 text-white/60 text-xs">
            <div>
              <p className="text-3xl font-display font-bold text-white">10K+</p>
              <p>Interviews run</p>
            </div>
            <div>
              <p className="text-3xl font-display font-bold text-white">4.9★</p>
              <p>User rating</p>
            </div>
            <div>
              <p className="text-3xl font-display font-bold text-white">24/7</p>
              <p>Always on</p>
            </div>
          </div>
        </div>
      </div>

      {/* Right form */}
      <div className="flex-1 flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-md">
          {isLogin ? <Login /> : <Signup />}
        </div>
      </div>
    </div>
  );
}
