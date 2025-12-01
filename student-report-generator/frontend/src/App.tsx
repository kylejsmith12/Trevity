import React from "react";

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import Layout from './components/Layout';
import TemplateConfiguration from './pages/TemplateConfiguration';
import ReportsView from './pages/ReportsView';
import QAQCPage from './pages/QAQCPage';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Navigate to="/template" replace />} />
            <Route path="/template" element={<TemplateConfiguration />} />
            <Route path="/reports" element={<ReportsView />} />
            <Route path="/qa-qc" element={<QAQCPage />} />
          </Routes>
        </Layout>
      </BrowserRouter>
      <ToastContainer position="bottom-right" autoClose={3000} />
    </ThemeProvider>
  );
}

export default App;