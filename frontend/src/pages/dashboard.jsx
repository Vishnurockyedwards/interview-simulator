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
} from 'lucide-react';

export default function DashboardPage() {
  const { user } = useAuth();
  const [dashData, setDashData] = useState(null);
  const [trends, setTrends] = useState([]);
  const [weakAreas, setWeakAreas] = useState([]);
  const [recentInterviews, setRecentInterviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const [dash, trendData, weak, interviews] = await Promise.allSettled([
          analyticsService.getDashboard(),
          analyticsService.getTrends(),
          analyticsService.getWeakAreas(),
          interviewService.getInterviews({ limit: 5 }),
        ]);

        if (dash.status === 'fulfilled') setDashData(dash.value);
        if (trendData.status === 'fulfilled')
          setTrends(trendData.value?.trends || trendData.value || []);
        if (weak.status === 'fulfilled')
          setWeakAreas(weak.value?.weakAreas || weak.value || []);
        if (interviews.status === 'fulfilled')
          setRecentInterviews(
            interviews.value?.interviews || interviews.value || []
          );
      } catch (err) {
        setError('Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-20">
        <Loader size="lg" text="Loading your dashboard..." />
      </div>
    );
  }

  const stats = dashData || {};

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 dark:text-white">
            Welcome back, {(user?.full_name || user?.name)?.split(' ')[0] || 'there'}
          </h1>
          <p className="mt-1 text-gray-500 dark:text-gray-400">
            Track your interview preparation progress.
          </p>
        </div>
        <Link to="/interview">
          <Button size="md">
            <Play className="w-4 h-4 mr-2" />
            New Interview
          </Button>
        </Link>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6 mb-8">
        <AnalyticsCard
          icon={Target}
          label="Avg. Score"
          value={`${stats.avgScore ?? 78}%`}
          change={stats.scoreChange ?? 5}
          color="primary"
        />
        <AnalyticsCard
          icon={TrendingUp}
          label="Total Interviews"
          value={stats.totalInterviews ?? 12}
          change={stats.interviewChange ?? 20}
          color="green"
        />
        <AnalyticsCard
          icon={Clock}
          label="Practice Hours"
          value={stats.practiceHours ?? '8.5'}
          change={stats.hoursChange ?? 15}
          color="amber"
        />
        <AnalyticsCard
          icon={Award}
          label="Best Score"
          value={`${stats.bestScore ?? 95}%`}
          color="blue"
        />
      </div>

      {/* Charts and weak areas */}
      <div className="grid lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2">
          <ScoreChart data={trends} />
        </div>
        <div>
          <WeakAreas areas={weakAreas} />
        </div>
      </div>

      {/* Recent interviews */}
      <div className="glass-card p-6">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
            Recent Interviews
          </h3>
        </div>

        {recentInterviews.length > 0 ? (
          <div className="space-y-3">
            {recentInterviews.map((interview, index) => (
              <Link
                key={interview._id || interview.id || index}
                to={`/interview/${interview._id || interview.id}`}
                className="flex items-center justify-between p-4 rounded-xl bg-gray-50 dark:bg-gray-800/50 hover:bg-gray-100 dark:hover:bg-gray-800 transition-all group"
              >
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-xl gradient-bg flex items-center justify-center text-white text-sm font-bold">
                    {(interview.score ?? interview.overallScore ?? 0)}
                  </div>
                  <div>
                    <p className="font-medium text-gray-900 dark:text-white text-sm">
                      {interview.role || 'Interview'}
                    </p>
                    <p className="text-xs text-gray-500 dark:text-gray-400 flex items-center gap-1">
                      <Calendar className="w-3 h-3" />
                      {interview.createdAt
                        ? new Date(interview.createdAt).toLocaleDateString()
                        : 'Recent'}
                      <span className="capitalize ml-2">
                        {interview.difficulty || ''}
                      </span>
                    </p>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-gray-400 group-hover:text-primary-500 transition-colors" />
              </Link>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500 dark:text-gray-400 mb-4">
              No interviews yet. Start practicing!
            </p>
            <Link to="/interview">
              <Button size="md">
                <Play className="w-4 h-4 mr-2" />
                Start Your First Interview
              </Button>
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}
