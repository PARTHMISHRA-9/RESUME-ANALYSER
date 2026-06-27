import React from "react";
import { useParams } from "react-router-dom";

const AnalysisDetail = () => {
  const { id } = useParams();
  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Analysis Detail</h1>
      <p className="text-gray-500">Loading analysis {id}...</p>
    </div>
  );
};

export default AnalysisDetail;

