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
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Grid,
  IconButton,
  Card,
  CardContent,
} from '@mui/material';
import {
  Edit as EditIcon,
  Refresh as RefreshIcon,
  ExpandMore as ExpandMoreIcon,
  Delete as DeleteIcon,
  Add as AddIcon,
} from '@mui/icons-material';
import { toast } from 'react-toastify';
import { useStore } from '../store/useStore';
import { reportsApi } from '../services/api';

export default function QAQCPage() {
  const { reports, setReports } = useStore();
  const [loading, setLoading] = useState(false);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [selectedReport, setSelectedReport] = useState<any>(null);
  const [editedData, setEditedData] = useState<any>({});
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

  const parseReportData = (reportDataString: string) => {
    try {
      return typeof reportDataString === 'string' 
        ? JSON.parse(reportDataString) 
        : reportDataString;
    } catch {
      return {};
    }
  };

  const handleEditReport = (report: any) => {
    setSelectedReport(report);
    setEditedData(parseReportData(report.report_data));
    setModifiedBy('');
    setEditDialogOpen(true);
  };

  const handleCloseDialog = () => {
    setEditDialogOpen(false);
    setSelectedReport(null);
    setEditedData({});
    setModifiedBy('');
  };

  const handleFieldChange = (section: string, index: number | null, field: string, value: any) => {
    setEditedData((prev: any) => {
      const newData = { ...prev };
      
      if (index !== null) {
        // Array item update
        if (!Array.isArray(newData[section])) {
          newData[section] = [];
        }
        newData[section][index] = {
          ...newData[section][index],
          [field]: value,
        };
      } else {
        // Direct field update
        newData[field] = value;
      }
      
      return newData;
    });
  };

  const handleAddArrayItem = (section: string) => {
    setEditedData((prev: any) => {
      const newData = { ...prev };
      if (!Array.isArray(newData[section])) {
        newData[section] = [];
      }
      newData[section].push({});
      return newData;
    });
  };

  const handleRemoveArrayItem = (section: string, index: number) => {
    setEditedData((prev: any) => {
      const newData = { ...prev };
      if (Array.isArray(newData[section])) {
        newData[section].splice(index, 1);
      }
      return newData;
    });
  };

  const handleSaveChanges = async () => {
    if (!modifiedBy.trim()) {
      toast.error('Please enter your name');
      return;
    }

    try {
      await reportsApi.update(selectedReport.id, {
        report_data: JSON.stringify(editedData),
        modified_by: modifiedBy,
      });
      toast.success('Report updated successfully!');
      handleCloseDialog();
      fetchReports();
    } catch (error: any) {
      toast.error('Failed to update report');
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  const renderArraySection = (title: string, section: string, data: any[]) => {
    if (!Array.isArray(data)) data = [];

    return (
      <Accordion defaultExpanded>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Typography variant="h6">{title} ({data.length})</Typography>
        </AccordionSummary>
        <AccordionDetails>
          <Box>
            {data.map((item, idx) => (
              <Card key={idx} sx={{ mb: 2, position: 'relative' }}>
                <CardContent>
                  <IconButton
                    size="small"
                    color="error"
                    sx={{ position: 'absolute', top: 8, right: 8 }}
                    onClick={() => handleRemoveArrayItem(section, idx)}
                  >
                    <DeleteIcon />
                  </IconButton>
                  <Grid container spacing={2}>
                    {Object.entries(item).map(([key, value]) => (
                      <Grid item xs={12} sm={6} key={key}>
                        <TextField
                          fullWidth
                          label={key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                          value={value || ''}
                          onChange={(e) => handleFieldChange(section, idx, key, e.target.value)}
                          size="small"
                        />
                      </Grid>
                    ))}
                  </Grid>
                </CardContent>
              </Card>
            ))}
            <Button
              startIcon={<AddIcon />}
              variant="outlined"
              size="small"
              onClick={() => handleAddArrayItem(section)}
            >
              Add {title.slice(0, -1)}
            </Button>
          </Box>
        </AccordionDetails>
      </Accordion>
    );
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

      <Dialog open={editDialogOpen} onClose={handleCloseDialog} maxWidth="lg" fullWidth>
        <DialogTitle>Edit Report - QA/QC</DialogTitle>
        <DialogContent dividers>
          {selectedReport && (
            <Box>
              <Box sx={{ mb: 3, p: 2, bgcolor: 'background.default', borderRadius: 1 }}>
                <Typography variant="body1" gutterBottom>
                  <strong>Student:</strong> {selectedReport.student_id} - {selectedReport.first_name}{' '}
                  {selectedReport.last_name}
                </Typography>
                <TextField
                  label="Modified By"
                  fullWidth
                  value={modifiedBy}
                  onChange={(e) => setModifiedBy(e.target.value)}
                  placeholder="Enter your name"
                  sx={{ mt: 2 }}
                  required
                />
              </Box>

              {/* Student Info Fields */}
              <Accordion defaultExpanded>
                <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                  <Typography variant="h6">Student Information</Typography>
                </AccordionSummary>
                <AccordionDetails>
                  <Grid container spacing={2}>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Student Name"
                        value={editedData.student_name || ''}
                        onChange={(e) => handleFieldChange('', null, 'student_name', e.target.value)}
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Student ID"
                        value={editedData.student_id || ''}
                        onChange={(e) => handleFieldChange('', null, 'student_id', e.target.value)}
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Grade Level"
                        type="number"
                        value={editedData.grade_level || ''}
                        onChange={(e) => handleFieldChange('', null, 'grade_level', parseInt(e.target.value))}
                      />
                    </Grid>
                  </Grid>
                </AccordionDetails>
              </Accordion>

              {/* Array Sections */}
              {editedData.grades && renderArraySection('Grades', 'grades', editedData.grades)}
              {editedData.attendance && renderArraySection('Attendance', 'attendance', editedData.attendance)}
              {editedData.behavior && renderArraySection('Behavior', 'behavior', editedData.behavior)}
              {editedData.sports && renderArraySection('Sports', 'sports', editedData.sports)}
              {editedData.clubs && renderArraySection('Clubs', 'clubs', editedData.clubs)}
              {editedData.hobbies && renderArraySection('Hobbies', 'hobbies', editedData.hobbies)}
              {editedData.awards && renderArraySection('Awards', 'awards', editedData.awards)}
              {editedData.comments && renderArraySection('Comments', 'comments', editedData.comments)}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Cancel</Button>
          <Button onClick={handleSaveChanges} variant="contained" color="primary">
            Save Changes
          </Button>
        </DialogActions>
      </Dialog>
    </Paper>
  );
}