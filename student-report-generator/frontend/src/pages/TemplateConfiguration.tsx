import React from "react";

import { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Autocomplete,
  TextField,
  FormGroup,
  FormControlLabel,
  Switch,
  Button,
  Divider,
  Alert,
} from '@mui/material';
import { Save as SaveIcon } from '@mui/icons-material';
import { toast } from 'react-toastify';
import { useStore } from '../store/useStore';
import { studentsApi, templatesApi } from '../services/api';

export default function TemplateConfiguration() {
  const { students, setStudents, selectedStudent, setSelectedStudent } = useStore();
  const [loading, setLoading] = useState(false);
  const [templateData, setTemplateData] = useState({
    include_grades: true,
    include_attendance: true,
    include_behavior: true,
    include_sports: false,
    include_clubs: false,
    include_hobbies: false,
    include_awards: false,
    include_comments: true,
  });

  useEffect(() => {
    fetchStudents();
  }, []);

  useEffect(() => {
    if (selectedStudent) {
      fetchTemplate(selectedStudent.student_id);
    }
  }, [selectedStudent]);

  const fetchStudents = async () => {
    try {
      const data = await studentsApi.getAll();
      setStudents(data);
    } catch (error) {
      toast.error('Failed to fetch students');
    }
  };

  const fetchTemplate = async (studentId: string) => {
    try {
      const data = await templatesApi.get(studentId);
      setTemplateData({
        include_grades: data.include_grades,
        include_attendance: data.include_attendance,
        include_behavior: data.include_behavior,
        include_sports: data.include_sports,
        include_clubs: data.include_clubs,
        include_hobbies: data.include_hobbies,
        include_awards: data.include_awards,
        include_comments: data.include_comments,
      });
    } catch (error: any) {
      if (error.response?.status === 404) {
        // No template exists yet, use defaults
        setTemplateData({
          include_grades: true,
          include_attendance: true,
          include_behavior: true,
          include_sports: false,
          include_clubs: false,
          include_hobbies: false,
          include_awards: false,
          include_comments: true,
        });
      } else {
        toast.error('Failed to fetch template');
      }
    }
  };

  const handleSave = async () => {
    if (!selectedStudent) {
      toast.error('Please select a student first');
      return;
    }

    setLoading(true);
    try {
      await templatesApi.save(selectedStudent.student_id, templateData);
      toast.success('Template saved successfully!');
    } catch (error) {
      toast.error('Failed to save template');
    } finally {
      setLoading(false);
    }
  };

  const handleToggle = (field: keyof typeof templateData) => {
    setTemplateData((prev) => ({
      ...prev,
      [field]: !prev[field],
    }));
  };

  return (
    <Paper sx={{ p: 4 }}>
      <Typography variant="h4" gutterBottom>
        Report Template Configuration
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Configure which attributes should be included in the auto-generated report for each student.
      </Typography>

      <Box sx={{ mb: 4 }}>
        <Autocomplete
          options={students}
          getOptionLabel={(option) =>
            `${option.student_id} - ${option.first_name} ${option.last_name}`
          }
          value={selectedStudent}
          onChange={(_, newValue) => setSelectedStudent(newValue)}
          renderInput={(params) => (
            <TextField
              {...params}
              label="Select Student"
              placeholder="Search by ID or name"
              fullWidth
            />
          )}
        />
      </Box>

      {selectedStudent && (
        <>
          <Alert severity="info" sx={{ mb: 3 }}>
            Configuring template for: <strong>{selectedStudent.student_id}</strong> -{' '}
            {selectedStudent.first_name} {selectedStudent.last_name}
          </Alert>

          <Typography variant="h6" gutterBottom>
            Report Attributes
          </Typography>
          <Divider sx={{ mb: 2 }} />

          <FormGroup>
            <FormControlLabel
              control={
                <Switch
                  checked={templateData.include_grades}
                  onChange={() => handleToggle('include_grades')}
                />
              }
              label="Include Grades (All semesters)"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={templateData.include_attendance}
                  onChange={() => handleToggle('include_attendance')}
                />
              }
              label="Include Attendance Records"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={templateData.include_behavior}
                  onChange={() => handleToggle('include_behavior')}
                />
              }
              label="Include Behavior Notes"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={templateData.include_sports}
                  onChange={() => handleToggle('include_sports')}
                />
              }
              label="Include Sports Activities"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={templateData.include_clubs}
                  onChange={() => handleToggle('include_clubs')}
                />
              }
              label="Include Club Memberships"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={templateData.include_hobbies}
                  onChange={() => handleToggle('include_hobbies')}
                />
              }
              label="Include Hobbies and Interests"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={templateData.include_awards}
                  onChange={() => handleToggle('include_awards')}
                />
              }
              label="Include Awards and Recognitions"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={templateData.include_comments}
                  onChange={() => handleToggle('include_comments')}
                />
              }
              label="Include Teacher Comments"
            />
          </FormGroup>

          <Box sx={{ mt: 4, display: 'flex', justifyContent: 'flex-end' }}>
            <Button
              variant="contained"
              startIcon={<SaveIcon />}
              onClick={handleSave}
              disabled={loading}
              size="large"
            >
              {loading ? 'Saving...' : 'Save Template'}
            </Button>
          </Box>
        </>
      )}

      {!selectedStudent && (
        <Alert severity="info">
          Please select a student to configure their report template.
        </Alert>
      )}
    </Paper>
  );
}