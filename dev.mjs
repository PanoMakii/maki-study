import { spawn } from 'node:child_process';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const rootDir = path.dirname(fileURLToPath(import.meta.url));
const isWin = process.platform === 'win32';

function isPortOpen(port) {
  return new Promise((resolve) => {
    const socket = new net.Socket();
    socket.setTimeout(600);
    socket.once('connect', () => {
      socket.destroy();
      resolve(true);
    });
    socket.once('timeout', () => {
      socket.destroy();
      resolve(false);
    });
    socket.once('error', () => {
      socket.destroy();
      resolve(false);
    });
    socket.connect(port, '127.0.0.1');
  });
}

async function main() {
  const children = [];
  const backendUp = await isPortOpen(8000);

  if (!backendUp) {
    console.log('[MAKI Study] Starting FastAPI backend on port 8000...');
    const backendProc = spawn(
      'python',
      ['-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', '8000', '--reload'],
      {
        cwd: path.join(rootDir, 'backend'),
        stdio: 'inherit',
        shell: isWin,
      }
    );
    children.push(backendProc);
  } else {
    console.log('[MAKI Study] Backend already active on port 8000.');
  }

  console.log('[MAKI Study] Starting Vite frontend on port 5173...');
  const frontendProc = spawn(
    'npm',
    ['--prefix', 'frontend', 'run', 'dev'],
    {
      cwd: rootDir,
      stdio: 'inherit',
      shell: isWin,
    }
  );
  children.push(frontendProc);

  const shutdown = () => {
    for (const child of children) {
      if (!child.killed) child.kill();
    }
    process.exit(0);
  };

  process.on('SIGINT', shutdown);
  process.on('SIGTERM', shutdown);

  frontendProc.on('exit', (code) => {
    for (const child of children) {
      if (child !== frontendProc && !child.killed) child.kill();
    }
    process.exit(code ?? 0);
  });
}

main();
