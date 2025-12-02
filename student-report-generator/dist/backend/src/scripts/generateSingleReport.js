import { generateReportForStudent } from "../services/reportGenerator";
async function main() {
    const studentId = process.argv[2];
    if (!studentId) {
        console.error('Please provide a student ID as an argument');
        process.exit(1);
    }
    try {
        const report = await generateReportForStudent(studentId);
        console.log('Generated report:', report);
        process.exit(0);
    }
    catch (err) {
        console.error('Failed to generate report:', err);
        process.exit(1);
    }
}
main();
