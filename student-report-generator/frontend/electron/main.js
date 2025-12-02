import { app, BrowserWindow } from 'electron';
import path from 'path';
import { fileURLToPath } from 'url';
import { fork } from 'child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged;

let apiProcess = null;

function startApiServer() {
  if (isDev) {
    console.log('DEV MODE: API server must be started manually (npm run dev:backend)');
    return;
  }

  // In production, backend is copied by electron-builder into:
  //   resources/backend/server.js
  const backendPath = path.join(
    process.resourcesPath,
    'backend',
    'server.js'
  );

  console.log('Starting backend:', backendPath);

  apiProcess = fork(backendPath, {
    env: {
      ...process.env,
      PORT: '3001',
      NODE_ENV: 'production'
    },
    stdio: 'ignore'
  });

  apiProcess.on('error', (err) => {
    console.error('Failed to start backend:', err);
  });

  apiProcess.on('exit', (code) => {
    console.log('Backend exited with code:', code);
  });
}

function createWindow() {
  const mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true
    }
  });

  if (isDev) {
    mainWindow.loadURL('http://localhost:5173');
    mainWindow.webContents.openDevTools();
  } else {
    const indexPath = path.resolve(__dirname, '../dist/index.html');
    console.log("Loading UI:", indexPath);
    mainWindow.loadFile(indexPath);
  }
}

app.whenReady().then(() => {
  startApiServer();

  // Give backend time to boot in production
  setTimeout(() => {
    createWindow();
  }, isDev ? 0 : 1500);

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (apiProcess) apiProcess.kill();
  if (process.platform !== 'darwin') app.quit();
});

app.on('before-quit', () => {
  if (apiProcess) apiProcess.kill();
});
