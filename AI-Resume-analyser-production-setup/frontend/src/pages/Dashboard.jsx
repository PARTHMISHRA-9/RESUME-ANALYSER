import React, { useState, useEffect } from 'react';
import { FiTrendingUp, FiUploadCloud, FiFileText, FiBarChart2 } from 'react-icons/fi';
import DashboardLayout from '../components/layouts/DashboardLayout';
import DashboardCard from '../components/common/DashboardCard';
import ResumeCard from '../components/common/ResumeCard';
import Loading from '../components/common/Loading';
import { useNavigate } from 'react-router-dom';
import useAuth from '../hooks/useAuth';
import resumeService from '../services/resumeService';
import profileService from '../services/profileService';
import toast from 'react-hot-toast';

const Dashboard = () => {
  const [resumes, setResumes] = useState([]);
  const [stats, setStats] = useState({ totalResumes: 0, totalAnalyses: 0, averageAtsScore: 0 });
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    // Fetch user's resumes
    const fetchResumes = async () => {
      try {
        setLoading(true);
        const [resumeResponse, statsResponse] = await Promise.all([
          resumeService.getResumes(1, 6),
          profileService.getStatistics(),
        ]);
        setResumes(resumeResponse.resumes || []);
        setStats(statsResponse.stats || { totalResumes: 0, totalAnalyses: 0, averageAtsScore: 0 });
      } catch (error) {
        toast.error(error.response?.data?.message || 'Unable to load dashboard');
      } finally {
        setLoading(false);
      }
    };

    fetchResumes();
  }, []);

  if (loading) return <Loading />;

  return (
    <DashboardLayout>
      {/* Welcome Section */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-dark-900 dark:text-white mb-2">
          Welcome back, {user?.fullName?.split(' ')[0]}!
        </h1>
        <p className="text-gray-600 dark:text-gray-400">Optimize your resume for ATS and land your dream job</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <DashboardCard
          title="Total Resumes"
          value={stats.totalResumes}
          icon={FiFileText}
          color="primary"
          description="Uploaded resumes"
        />
        <DashboardCard
          title="Average ATS Score"
          value={stats.averageAtsScore}
          icon={FiBarChart2}
          color="success"
          description="Across all resumes"
        />
        <DashboardCard
          title="Analyses Completed"
          value={stats.totalAnalyses}
          icon={FiTrendingUp}
          color="warning"
          trend={0}
          description="This month"
        />
        <DashboardCard
          title="Profile"
          value="Complete"
          icon={FiUploadCloud}
          color="error"
          description="Setup status"
        />
      </div>

      {/* Recent Resumes */}
      <div className="bg-white dark:bg-dark-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-dark-900 dark:text-white">Recent Resumes</h2>
          <button
            onClick={() => navigate('/resume/upload')}
            className="px-4 py-2 bg-primary-500 hover:bg-primary-600 text-white font-medium rounded-lg transition-colors"
          >
            Upload New
          </button>
        </div>

        {resumes.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {resumes.map((resume) => (
              <ResumeCard
                key={resume.id}
                resume={resume}
                onDownload={async (id) => {
                  try {
                    const blob = await resumeService.downloadResume(id);
                    const url = window.URL.createObjectURL(blob);
                    const link = document.createElement('a');
                    link.href = url;
                    link.download = resume.fileName || 'resume.pdf';
                    link.click();
                    window.URL.revokeObjectURL(url);
                  } catch (error) {
                    toast.error(error.response?.data?.message || 'Download failed');
                  }
                }}
                onDelete={async (id) => {
                  try {
                    await resumeService.deleteResume(id);
                    setResumes(resumes.filter((r) => r.id !== id));
                    toast.success('Resume deleted');
                  } catch (error) {
                    toast.error(error.response?.data?.message || 'Delete failed');
                  }
                }}
              />
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <FiUploadCloud className="w-16 h-16 mx-auto text-gray-400 mb-4" />
            <h3 className="text-lg font-semibold text-gray-700 dark:text-gray-300 mb-2">No resumes yet</h3>
            <p className="text-gray-600 dark:text-gray-400 mb-4">Upload your first resume to get started</p>
            <button
              onClick={() => navigate('/resume/upload')}
              className="inline-block px-6 py-2 bg-primary-500 hover:bg-primary-600 text-white font-medium rounded-lg transition-colors"
            >
              Upload Resume
            </button>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};

export default Dashboard;
