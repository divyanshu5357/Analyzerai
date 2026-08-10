import React, { useState } from 'react';
import Navbar from './components/Navbar';
import Upload from './components/Upload';
import Dashboard from './pages/Dashboard';
import Profile from './pages/Profile';
import CleanData from './pages/CleanData';
import Analytics from './pages/Analytics';
import Comparisons from './pages/Comparisons';
import ML from './pages/ML';
import AIAssistant from './components/AIAssistant';

export default function App() {
  const [activePage, setActivePage] = useState('dashboard');
  const [datasetMeta, setDatasetMeta] = useState(null);

  const handleUploadSuccess = (data) => {
    setDatasetMeta(data);
    setActivePage('dashboard');
  };

  const handleNewUpload = () => {
    setDatasetMeta(null);
  };

  return (
    <div className="min-h-screen bg-[#0b0f19] text-slate-100 flex flex-col antialiased">
      <Navbar
        activePage={activePage}
        setActivePage={setActivePage}
        datasetMeta={datasetMeta}
        onNewUpload={handleNewUpload}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-6 pt-6">
        {!datasetMeta ? (
          <Upload onUploadSuccess={handleUploadSuccess} />
        ) : (
          <>
            {activePage === 'dashboard' && <Dashboard datasetId={datasetMeta.dataset_id} />}
            {activePage === 'profile' && <Profile datasetId={datasetMeta.dataset_id} />}
            {activePage === 'cleandata' && <CleanData datasetId={datasetMeta.dataset_id} />}
            {activePage === 'analytics' && <Analytics datasetId={datasetMeta.dataset_id} />}
            {activePage === 'comparisons' && <Comparisons datasetId={datasetMeta.dataset_id} />}
            {activePage === 'ml' && <ML datasetId={datasetMeta.dataset_id} />}
          </>
        )}
      </main>

      {datasetMeta && (
        <AIAssistant
          datasetId={datasetMeta.dataset_id}
          activePage={activePage}
        />
      )}
    </div>
  );
}
