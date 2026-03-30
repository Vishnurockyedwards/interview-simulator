import { useLocation } from 'react-router-dom';
import { Brain } from 'lucide-react';
import Login from '../components/auth/Login';
import Signup from '../components/auth/Signup';

export default function AuthPage() {
  const location = useLocation();
  const isLogin = location.pathname === '/login';

  return (
    <div className="min-h-[calc(100vh-4rem)] flex">
      {/* Left decorative panel (hidden on mobile) */}
      <div className="hidden lg:flex lg:w-1/2 gradient-bg relative overflow-hidden">
        <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZyBmaWxsPSJub25lIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiPjxnIGZpbGw9IiNmZmYiIGZpbGwtb3BhY2l0eT0iMC4xIj48cGF0aCBkPSJNMzYgMzRoLTJ2LTRoMnYyaDR2MmgtdnptMC0yMGgtMnY0aDJ2MmgtNHYtMmgtMnYtNGgydi0yaDR2MnoiLz48L2c+PC9nPjwvc3ZnPg==')] opacity-30" />
        <div className="relative flex flex-col items-center justify-center w-full px-12">
          <div className="p-4 rounded-2xl bg-white/10 backdrop-blur-sm mb-8">
            <Brain className="w-12 h-12 text-white" />
          </div>
          <h2 className="text-3xl font-bold text-white text-center mb-4">
            AI Interview Simulator
          </h2>
          <p className="text-white/70 text-center max-w-md leading-relaxed">
            Practice with AI-generated interview questions, get real-time
            feedback, and track your progress towards landing your dream job.
          </p>
          <div className="mt-12 grid grid-cols-2 gap-4 w-full max-w-sm">
            {[
              { value: '10K+', label: 'Questions' },
              { value: '95%', label: 'Satisfaction' },
              { value: '500+', label: 'Topics' },
              { value: '24/7', label: 'Available' },
            ].map((s, i) => (
              <div
                key={i}
                className="bg-white/10 backdrop-blur-sm rounded-xl p-4 text-center"
              >
                <p className="text-2xl font-bold text-white">{s.value}</p>
                <p className="text-xs text-white/60 mt-1">{s.label}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right form panel */}
      <div className="flex-1 flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-md">
          {isLogin ? <Login /> : <Signup />}
        </div>
      </div>
    </div>
  );
}
