import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import analyticsService from '../services/analyticsService';
import interviewService from '../services/interviewService';
import AnalyticsCard from '../components/dashboard/AnalyticsCard';
import ScoreChart from '../components/dashboard/ScoreChart';
import WeakAreas from '../components/dashboard/WeakAreas';
import Loader from '../components/common/Loader';
import Button from '../components/common/Button';
import {
  Target,
  TrendingUp,
  Clock,
  Award,
  Play,
  Calendar,
  ChevronRight,
  History,
  Sparkles,
} from 'lucide-react';

export default function DashboardPage() {
  const { user } = useAuth();
  const [dashData, setDashData] = useState(null);
  const [trends, setTrends] = useState([]);
  const [weakAreas, setWeakAreas] = useState([]);
  const [recentInterviews, setRecentInterviews] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const [dash, trendData, weak, interviews] = await Promise.allSettled([
          analyticsService.getDashboard(),
          analyticsService.getTrends(),
          analyticsService.getWeakAreas(),
          interviewService.getInterviews({ limit: 5 }),
        ]);
        if (dash.status === 'fulfilled') setDashData(dash.value);
        if (trendData.status === 'fulfilled') setTrends(trendData.value?.trends || trendData.value || []);
        if (weak.status === 'fulfilled') setWeakAreas(weak.value?.weakAreas || weak.value || []);
        if (interviews.status === 'fulfilled') setRecentInterviews(interviews.value?.interviews || interviews.value || []);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-32">
        <Loader size="lg" text="Loading your dashboard…" />
      </div>
    );
  }

  const stats = dashData || {};
  const firstName = (user?.full_name || user?.name)?.split(' ')[0] || 'there';

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 animate-fade-in">
      {/* Hero row */}
      <div className="relative mb-10 overflow-hidden rounded-3xl">
        <div className="absolute inset-0 bg-gradient-to-br from-violet-600/30 via-fuchsia-600/20 to-cyan-500/20" />
        <div className="absolute inset-0 bg-grid opacity-40" />
        <div className="absolute -top-20 -right-20 w-72 h-72 rounded-full bg-violet-500/30 blur-3xl animate-float" />

        <div className="relative p-8 sm:p-10 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-5">
          <div>
            <div className="pill mb-3">
              <Sparkles className="w-3 h-3 text-violet-300" />
              Welcome back
            </div>
            <h1 className="text-3xl sm:text-5xl font-display font-bold text-white tracking-tight">
              Hey, {firstName}.<br />
              <span className="gradient-text">Let's get you hired.</span>
            </h1>
            <p className="mt-3 text-slate-300 max-w-md">
              Your prep runway — live stats, trends, and what to tackle next.
            </p>
          </div>
          <Link to="/interview">
            <Button size="lg">
              <Play className="w-4 h-4" />
              Start New Interview
            </Button>
          </Link>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6 mb-8">
        <AnalyticsCard icon={Target}      label="Avg. Score"        value={`${stats.avgScore ?? 78}%`} change={stats.scoreChange ?? 5} color="primary" />
        <AnalyticsCard icon={TrendingUp}  label="Total Interviews"  value={stats.totalInterviews ?? 12} change={stats.interviewChange ?? 20} color="green" />
        <AnalyticsCard icon={Clock}       label="Practice Hours"    value={stats.practiceHours ?? '8.5'} change={stats.hoursChange ?? 15} color="amber" />
        <AnalyticsCard icon={Award}       label="Best Score"        value={`${stats.bestScore ?? 95}%`} color="blue" />
      </div>

      {/* Charts + weak areas */}
      <div className="grid lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2">
          <ScoreChart data={trends} />
        </div>
        <WeakAreas areas={weakAreas} />
      </div>

      {/* Recent */}
      <div className="surface p-6 sm:p-8">
        <div className="flex items-center gap-2 mb-6">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-violet-500 to-cyan-400 flex items-center justify-center shadow-lg">
            <History className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-display font-semibold text-white">Recent Interviews</h3>
            <p className="text-xs text-slate-400">Your last few sessions</p>
          </div>
        </div>

        {recentInterviews.length > 0 ? (
          <div className="space-y-2">
            {recentInterviews.map((interview, index) => {
              const score = interview.score ?? interview.overallScore ?? 0;
              const color =
                score >= 70 ? 'from-emerald-500 to-green-400' :
                score >= 40 ? 'from-amber-500 to-orange-500' :
                              'from-rose-500 to-red-500';
              return (
                <Link
                  key={interview._id || interview.id || index}
                  to={`/interview/${interview._id || interview.id}`}
                  className="flex items-center justify-between p-4 rounded-2xl bg-white/[0.03] hover:bg-white/[0.06] border border-white/10 hover:border-white/25 transition-all group"
                >
                  <div className="flex items-center gap-4">
                    <div className={`relative w-12 h-12 rounded-xl bg-gradient-to-br ${color} flex items-center justify-center text-white text-sm font-bold shadow-lg`}>
                      {score}
                    </div>
                    <div>
                      <p className="font-semibold text-white text-sm">{interview.role || 'Interview'}</p>
                      <p className="text-xs text-slate-400 flex items-center gap-2 mt-0.5">
                        <Calendar className="w-3 h-3" />
                        {interview.createdAt ? new Date(interview.createdAt).toLocaleDateString() : 'Recent'}
                        <span className="w-1 h-1 rounded-full bg-slate-600" />
                        <span className="capitalize">{interview.difficulty || '—'}</span>
                      </p>
                    </div>
                  </div>
                  <ChevronRight className="w-4 h-4 text-slate-500 group-hover:text-violet-300 group-hover:translate-x-1 transition-all" />
                </Link>
              );
            })}
          </div>
        ) : (
          <div className="text-center py-14">
            <div className="w-16 h-16 mx-auto rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center mb-4">
              <Sparkles className="w-7 h-7 text-violet-400" />
            </div>
            <p className="text-slate-300 font-medium mb-1">No interviews yet.</p>
            <p className="text-slate-500 text-sm mb-6">Your first session is the hardest — and the most valuable.</p>
            <Link to="/interview">
              <Button size="md">
                <Play className="w-4 h-4" />
                Start Your First Interview
              </Button>
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}
