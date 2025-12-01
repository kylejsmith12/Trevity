import { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Chip,
} from '@mui/material';
import { Edit as EditIcon, Refresh as RefreshIcon } from '@mui/icons-material';
import { toast } from 'react-toastify';
import { useStore } from '../store/useStore';
import { reportsApi } from '../services/api';

export default function QAQCPage() {
  const { reports, setReports } = useStore();
  const [loading, setLoading] = useState(false);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [selectedReport, setSelectedReport] = useState<any>(null);
  const [editedData, setEditedData] = useState('');
  const [modifiedBy, setModifiedBy] = useState('');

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

  const handleEditReport = (report: any) => {
    setSelectedReport(report);
    setEditedData(JSON.stringify(report.report_data, null, 2));
    setModifiedBy('');
    setEditDialogOpen(true);
  };

  const handleCloseDialog = () => {
    setEditDialogOpen(false);
    setSelectedReport(null);
    setEditedData('');
    setModifiedBy('');
  };

  const handleSaveChanges = async () => {
    if (!modifiedBy.trim()) {
      toast.error('Please enter your name');
      return;
    }

    try {
      const parsedData = JSON.parse(editedData);
      await reportsApi.update(selectedReport.id, {
        report_data: parsedData,
        modified_by: modifiedBy,
      });
      toast.success('Report updated successfully!');
      handleCloseDialog();
      fetchReports();
    } catch (error: any) {
      if (error instanceof SyntaxError) {
        toast.error('Invalid JSON format');
      } else {
        toast.error('Failed to update report');
      }
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  return (
    <Paper sx={{ p: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box>
          <Typography variant="h4" gutterBottom>
            QA/QC - Quality Assurance
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Review and correct generated reports. All modifications are tracked.
          </Typography>
        </Box>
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
              <TableCell>Last Modified</TableCell>
              <TableCell align="right">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {loading ? (
              <TableRow>
                <TableCell colSpan={6} align="center">
                  Loading reports...
                </TableCell>
              </TableRow>
            ) : reports.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} align="center">
                  No reports available for QA/QC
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
                  <TableCell>
                    {report.is_modified ? (
                      <>
                        {formatDate(report.modified_at)}
                        <br />
                        <Typography variant="caption" color="text.secondary">
                          by {report.modified_by}
                        </Typography>
                      </>
                    ) : (
                      '-'
                    )}
                  </TableCell>
                  <TableCell align="right">
                    <Button
                      variant="outlined"
                      size="small"
                      startIcon={<EditIcon />}
                      onClick={() => handleEditReport(report)}
                    >
                      Edit
                    </Button>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog open={editDialogOpen} onClose={handleCloseDialog} maxWidth="md" fullWidth>
        <DialogTitle>Edit Report - QA/QC</DialogTitle>
        <DialogContent>
          {selectedReport && (
            <Box sx={{ mt: 2 }}>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Student: {selectedReport.student_id} - {selectedReport.first_name}{' '}
                {selectedReport.last_name}
              </Typography>

              <TextField
                label="Modified By"
                fullWidth
                value={modifiedBy}
                onChange={(e) => setModifiedBy(e.target.value)}
                placeholder="Enter your name"
                sx={{ mt: 2, mb: 2 }}
                required
              />

              <Typography variant="subtitle2" gutterBottom>
                Report Data (JSON format)
              </Typography>
              <TextField
                multiline
                rows={20}
                fullWidth
                value={editedData}
                onChange={(e) => setEditedData(e.target.value)}
                sx={{ fontFamily: 'monospace' }}
              />
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Cancel</Button>
          <Button onClick={handleSaveChanges} variant="contained">
            Save Changes
          </Button>
        </DialogActions>
      </Dialog>
    </Paper>
  );
}