import React from "react";
import { Link } from "react-router-dom";

const ResumeHistory = () => {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Resume History</h1>
      <div className="text-center py-12">
        <p className="text-gray-500 mb-4">No resumes uploaded yet</p>
        <Link
          to="/resume/upload"
          className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600"
        >
          Upload Resume
        </Link>
      </div>
    </div>
  );
};

export default ResumeHistory;

