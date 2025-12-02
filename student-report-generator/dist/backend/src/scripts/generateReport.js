import { generateAllReports } from "../services/reportGenerator";
async function main() {
    try {
        const { count, filepath } = await generateAllReports();
        console.log(`Successfully generated ${count} reports. Saved to ${filepath}`);
        process.exit(0);
    }
    catch (err) {
        console.error('Failed to generate reports:', err);
        process.exit(1);
    }
}
main();
