'use client';
import { useCallback, useState } from 'react';
import { Upload, X, FileText, Database, Code, File } from 'lucide-react';

interface Props {
  onFilesChange: (files: File[]) => void;
}

function getFileIcon(name: string) {
  const ext = name.split('.').pop()?.toLowerCase();
  if (['csv'].includes(ext || '')) return Database;
  if (['py', 'js', 'ts', 'java', 'go', 'rb', 'php'].includes(ext || '')) return Code;
  if (['txt', 'pdf', 'md'].includes(ext || '')) return FileText;
  return File;
}

export default function UploadZone({ onFilesChange }: Props) {
  const [files, setFiles] = useState<File[]>([]);
  const [dragging, setDragging] = useState(false);

  const addFiles = useCallback((newFiles: FileList | null) => {
    if (!newFiles) return;
    const arr = Array.from(newFiles);
    setFiles(prev => {
      const updated = [...prev, ...arr];
      onFilesChange(updated);
      return updated;
    });
  }, [onFilesChange]);

  const removeFile = (i: number) => {
    setFiles(prev => {
      const updated = prev.filter((_, idx) => idx !== i);
      onFilesChange(updated);
      return updated;
    });
  };

  return (
    <div className="space-y-4">
      <div
        className={`relative border-2 border-dashed rounded-2xl p-8 text-center transition-all cursor-pointer ${
          dragging
            ? 'border-indigo-400 bg-indigo-500/10'
            : 'border-indigo-500/30 hover:border-indigo-400/60 hover:bg-indigo-500/5'
        }`}
        onDragOver={e => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={e => { e.preventDefault(); setDragging(false); addFiles(e.dataTransfer.files); }}
        onClick={() => document.getElementById('file-input')?.click()}
      >
        <input
          id="file-input" type="file" multiple className="hidden"
          accept=".csv,.py,.js,.ts,.java,.go,.rb,.php,.txt,.pdf,.md"
          onChange={e => addFiles(e.target.files)}
        />
        <div className="flex flex-col items-center gap-3">
          <div className={`p-4 rounded-2xl transition-all ${dragging ? 'bg-indigo-500/20 scale-110' : 'bg-indigo-500/10'}`}>
            <Upload className="w-8 h-8 text-indigo-400" />
          </div>
          <div>
            <p className="text-slate-300 font-medium">Drop files here or click to upload</p>
            <p className="text-slate-500 text-sm mt-1">CSV datasets, Python/JS code, PDF policy docs, prompt templates</p>
          </div>
          <div className="flex gap-2 flex-wrap justify-center">
            {['.csv', '.py', '.js', '.java', '.pdf', '.txt'].map(ext => (
              <span key={ext} className="text-xs font-mono bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 px-2 py-0.5 rounded">
                {ext}
              </span>
            ))}
          </div>
        </div>
      </div>

      {files.length > 0 && (
        <div className="space-y-2">
          {files.map((file, i) => {
            const Icon = getFileIcon(file.name);
            return (
              <div key={i} className="flex items-center gap-3 p-3 rounded-xl bg-white/5 border border-white/10">
                <div className="p-2 rounded-lg bg-indigo-500/10">
                  <Icon className="w-4 h-4 text-indigo-400" />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-slate-300 truncate">{file.name}</p>
                  <p className="text-xs text-slate-500">{(file.size / 1024).toFixed(1)} KB</p>
                </div>
                <button
                  onClick={e => { e.stopPropagation(); removeFile(i); }}
                  className="p-1 rounded hover:bg-red-500/20 text-slate-500 hover:text-red-400 transition-colors"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
