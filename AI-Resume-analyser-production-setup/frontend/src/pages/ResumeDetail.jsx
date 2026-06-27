import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { FiArrowLeft, FiDownload, FiRefreshCw } from 'react-icons/fi';
import toast from 'react-hot-toast';
import DashboardLayout from '../components/layouts/DashboardLayout';
import ATSScoreCircle from '../components/common/ATSScoreCircle';
import HistoryTable from '../components/common/HistoryTable';
import Loading from '../components/common/Loading';
import resumeService from '../services/resumeService';

const ResumeDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [resume, setResume] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [reanalyzing, setReanalyzing] = useState(false);
  const [jobDescription, setJobDescription] = useState('');

  const loadResume = useCallback(async () => {
    try {
      const response = await resumeService.getResume(id);
      setResume(response.resume);
      setAnalysis(response.analysis);
      setJobDescription(response.resume?.jobDescription || '');
    } catch (error) {
      toast.error(error.response?.data?.message || 'Unable to load resume');
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  }, [id, navigate]);

  useEffect(() => {
    loadResume();
  }, [loadResume]);

  const downloadResume = async () => {
    try {
      const blob = await resumeService.downloadResume(id);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = resume?.fileName || 'resume.pdf';
      link.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      toast.error(error.response?.data?.message || 'Download failed');
    }
  };

  const reanalyze = async () => {
    try {
      setReanalyzing(true);
      const response = await resumeService.analyzeResume(id, jobDescription);
      setAnalysis(response.analysis);
      setResume((current) => current ? { ...current, jobDescription, atsScore: response.analysis?.atsScore } : current);
      toast.success('Analysis refreshed');
    } catch (error) {
      toast.error(error.response?.data?.message || 'Analysis failed');
    } finally {
      setReanalyzing(false);
    }
  };

  if (loading) return <Loading />;

  const keywordAnalysis = analysis?.keywordAnalysis || {};
  const scores = analysis?.scores || {};
  const aiRecommendations = analysis?.aiRecommendations || {};
  const score = analysis?.atsScore || resume?.atsScore || 0;
  const columns = [
    { key: 'category', label: 'Category' },
    { key: 'suggestion', label: 'Recommendation' },
    { key: 'impact', label: 'Impact' },
  ];

  return (
    <DashboardLayout>
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between mb-8">
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate('/dashboard')}
            className="p-2 hover:bg-gray-100 dark:hover:bg-dark-700 rounded-lg transition-colors"
          >
            <FiArrowLeft size={24} className="text-dark-900 dark:text-white" />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-dark-900 dark:text-white">{resume?.fileName}</h1>
            <p className="text-gray-600 dark:text-gray-400">
              Uploaded on {new Date(resume?.createdAt).toLocaleDateString()}
            </p>
          </div>
        </div>
        <button
          onClick={reanalyze}
          disabled={reanalyzing}
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-primary-500 px-4 py-2 font-medium text-white hover:bg-primary-600 disabled:opacity-60"
        >
          <FiRefreshCw className={reanalyzing ? 'animate-spin' : ''} />
          Reanalyze
        </button>
      </div>

      <div className="mb-8 bg-white dark:bg-dark-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6">
        <label htmlFor="jobDescription" className="block text-sm font-semibold text-gray-800 dark:text-gray-200 mb-3">
          Target Job Description
        </label>
        <textarea
          id="jobDescription"
          rows="6"
          value={jobDescription}
          onChange={(event) => setJobDescription(event.target.value)}
          className="w-full resize-none rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-dark-900 px-4 py-3 text-gray-900 dark:text-white focus:border-primary-500 focus:ring-2 focus:ring-primary-500 focus:ring-opacity-40"
          placeholder="Paste or update the job description, then reanalyze."
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <div className="bg-white dark:bg-dark-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-8 flex flex-col items-center">
          <ATSScoreCircle score={score} size="lg" />
          <button
            onClick={downloadResume}
            className="mt-6 w-full py-2 px-4 bg-primary-500 hover:bg-primary-600 text-white font-medium rounded-lg transition-colors flex items-center justify-center gap-2"
          >
            <FiDownload size={18} />
            Download
          </button>
        </div>

        <div className="lg:col-span-2 bg-white dark:bg-dark-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-8">
          <h2 className="text-xl font-bold text-dark-900 dark:text-white mb-6">Analysis Summary</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <SummaryItem label="Job Match" value={`${analysis?.matchScore || 0}%`} tone="primary" />
            <SummaryItem label="Keyword Score" value={`${keywordAnalysis.score || 0}%`} tone="success" />
            <SummaryItem label="Keywords Found" value={keywordAnalysis.found?.length || 0} tone="primary" />
            <SummaryItem label="Missing Keywords" value={keywordAnalysis.missing?.length || 0} tone="warning" />
            <SummaryItem label="Structure" value={`${scores.structure || 0}%`} tone="success" />
            <SummaryItem label="Formatting" value={`${scores.formatting || 0}%`} tone="error" />
          </div>
        </div>
      </div>

      <div className="bg-white dark:bg-dark-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-8">
        <h2 className="text-xl font-bold text-dark-900 dark:text-white mb-6">Recommended Improvements</h2>
        <HistoryTable data={analysis?.suggestions || []} columns={columns} sortable={false} />
      </div>

      {keywordAnalysis.missing?.length > 0 && (
        <div className="mt-8 bg-white dark:bg-dark-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-8">
          <h2 className="text-xl font-bold text-dark-900 dark:text-white mb-4">Missing Keywords</h2>
          <div className="flex flex-wrap gap-2">
            {keywordAnalysis.missing.slice(0, 30).map((keyword) => (
              <span key={keyword} className="rounded-full bg-warning-50 px-3 py-1 text-sm font-medium text-warning-700 dark:bg-dark-900 dark:text-warning-400">
                {keyword}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-8">
        {Object.entries(aiRecommendations).map(([title, items]) => (
          <div key={title} className="bg-white dark:bg-dark-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6">
            <h3 className="text-lg font-bold text-dark-900 dark:text-white mb-4">
              {title.replace(/([A-Z])/g, ' $1').replace(/^./, (char) => char.toUpperCase())}
            </h3>
            <ul className="space-y-3 text-gray-700 dark:text-gray-300">
              {(items || []).map((item, index) => (
                <li key={`${title}-${index}`} className="rounded-lg bg-gray-50 dark:bg-dark-900 p-3">
                  {item}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </DashboardLayout>
  );
};

const SummaryItem = ({ label, value, tone }) => {
  const tones = {
    primary: 'text-primary-600 dark:text-primary-400',
    success: 'text-success-600 dark:text-success-400',
    warning: 'text-warning-600 dark:text-warning-400',
    error: 'text-error-600 dark:text-error-400',
  };

  return (
    <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-dark-900 rounded-lg">
      <span className="text-gray-700 dark:text-gray-300">{label}</span>
      <span className={`text-2xl font-bold ${tones[tone]}`}>{value}</span>
    </div>
  );
};

export default ResumeDetail;
