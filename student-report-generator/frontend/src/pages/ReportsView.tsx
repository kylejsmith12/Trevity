import { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  Box,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Grid,
  Card,
  CardContent,
  Divider,
} from '@mui/material';
import { Visibility as VisibilityIcon, Refresh as RefreshIcon } from '@mui/icons-material';
import { toast } from 'react-toastify';
import { useStore } from '../store/useStore';
import { reportsApi } from '../services/api';

export default function ReportsView() {
  const { reports, setReports } = useStore();
  const [loading, setLoading] = useState(false);
  const [selectedReport, setSelectedReport] = useState<any>(null);
  const [dialogOpen, setDialogOpen] = useState(false);

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReports = async () => {
    setLoading(true);
    try {
      const data = await reportsApi.getAll();
      setReports(data);
    } catch (error) {
      toast.error('Failed to fetch reports');
    } finally {
      setLoading(false);
    }
  };

  const handleViewReport = (report: any) => {
    setSelectedReport(report);
    setDialogOpen(true);
  };

  const handleCloseDialog = () => {
    setDialogOpen(false);
    setSelectedReport(null);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  const parseReportData = (reportDataString: string) => {
    try {
      return typeof reportDataString === 'string' 
        ? JSON.parse(reportDataString) 
        : reportDataString;
    } catch {
      return {};
    }
  };

  const renderSection = (title: string, data: any) => {
    if (!data || (Array.isArray(data) && data.length === 0)) {
      return null;
    }

    return (
      <Box sx={{ mb: 3 }}>
        <Typography variant="h6" color="primary" gutterBottom>
          {title}
        </Typography>
        <Divider sx={{ mb: 2 }} />
        {Array.isArray(data) ? (
          data.map((item, idx) => (
            <Card key={idx} sx={{ mb: 2, bgcolor: 'background.default' }}>
              <CardContent>
                {Object.entries(item).map(([key, value]) => (
                  <Typography key={key} variant="body2" sx={{ mb: 0.5 }}>
                    <strong>{key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}:</strong>{' '}
                    {value?.toString() || 'N/A'}
                  </Typography>
                ))}
              </CardContent>
            </Card>
          ))
        ) : (
          <Card sx={{ bgcolor: 'background.default' }}>
            <CardContent>
              {Object.entries(data).map(([key, value]) => (
                <Typography key={key} variant="body2" sx={{ mb: 0.5 }}>
                  <strong>{key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}:</strong>{' '}
                  {value?.toString() || 'N/A'}
                </Typography>
              ))}
            </CardContent>
          </Card>
        )}
      </Box>
    );
  };

  return (
    <Paper sx={{ p: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">Generated Reports</Typography>
        <Button
          variant="contained"
          startIcon={<RefreshIcon />}
          onClick={fetchReports}
          disabled={loading}
        >
          Refresh
        </Button>
      </Box>

      <TableContainer>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Student ID</TableCell>
              <TableCell>Student Name</TableCell>
              <TableCell>Generated At</TableCell>
              <TableCell>Status</TableCell>
              <TableCell align="right">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {loading ? (
              <TableRow>
                <TableCell colSpan={5} align="center">
                  Loading reports...
                </TableCell>
              </TableRow>
            ) : reports.length === 0 ? (
              <TableRow>
                <TableCell colSpan={5} align="center">
                  No reports found. Reports will appear here after generation.
                </TableCell>
              </TableRow>
            ) : (
              reports.map((report: any) => (
                <TableRow key={report.id}>
                  <TableCell>{report.student_id}</TableCell>
                  <TableCell>
                    {report.first_name} {report.last_name}
                  </TableCell>
                  <TableCell>{formatDate(report.generated_at)}</TableCell>
                  <TableCell>
                    {report.is_modified ? (
                      <Chip label="Modified" color="warning" size="small" />
                    ) : (
                      <Chip label="Original" color="success" size="small" />
                    )}
                  </TableCell>
                  <TableCell align="right">
                    <Button
                      variant="outlined"
                      size="small"
                      startIcon={<VisibilityIcon />}
                      onClick={() => handleViewReport(report)}
                    >
                      View
                    </Button>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog open={dialogOpen} onClose={handleCloseDialog} maxWidth="lg" fullWidth>
        <DialogTitle>
          <Box>
            <Typography variant="h5">Report Details</Typography>
            {selectedReport?.is_modified && (
              <Chip
                label={`Modified on ${formatDate(selectedReport.modified_at)} by ${selectedReport.modified_by}`}
                color="warning"
                size="small"
                sx={{ mt: 1 }}
              />
            )}
          </Box>
        </DialogTitle>
        <DialogContent dividers>
          {selectedReport && (() => {
            const reportData = parseReportData(selectedReport.report_data);
            
            return (
              <Box>
                {/* Student Info */}
                <Grid container spacing={2} sx={{ mb: 3 }}>
                  <Grid item xs={12} md={6}>
                    <Typography variant="body1">
                      <strong>Student:</strong> {reportData.student_name || 'N/A'}
                    </Typography>
                  </Grid>
                  <Grid item xs={12} md={6}>
                    <Typography variant="body1">
                      <strong>Student ID:</strong> {reportData.student_id || 'N/A'}
                    </Typography>
                  </Grid>
                  <Grid item xs={12} md={6}>
                    <Typography variant="body1">
                      <strong>Grade Level:</strong> {reportData.grade_level || 'N/A'}
                    </Typography>
                  </Grid>
                  <Grid item xs={12} md={6}>
                    <Typography variant="body1">
                      <strong>Generated:</strong> {formatDate(selectedReport.generated_at)}
                    </Typography>
                  </Grid>
                </Grid>

                <Divider sx={{ my: 3 }} />

                {/* Report Sections */}
                {renderSection('Grades', reportData.grades)}
                {renderSection('Attendance', reportData.attendance)}
                {renderSection('Behavior', reportData.behavior)}
                {renderSection('Sports', reportData.sports)}
                {renderSection('Clubs', reportData.clubs)}
                {renderSection('Hobbies', reportData.hobbies)}
                {renderSection('Awards', reportData.awards)}
                {renderSection('Comments', reportData.comments)}
              </Box>
            );
          })()}
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Close</Button>
        </DialogActions>
      </Dialog>
    </Paper>
  );
}