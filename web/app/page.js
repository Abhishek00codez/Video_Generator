'use client';

import { useEffect, useMemo, useState } from 'react';

export default function Home() {
  const [mode, setMode] = useState('trend');
  const [topic, setTopic] = useState('');
  const [storyPrompt, setStoryPrompt] = useState('');
  const [status, setStatus] = useState('Ready.');
  const [isGenerating, setIsGenerating] = useState(false);
  const [runs, setRuns] = useState([]);
  const [activeRun, setActiveRun] = useState(null);
  const [showSettings, setShowSettings] = useState(false);
  const [language, setLanguage] = useState('en');
  const [targetDuration, setTargetDuration] = useState(45);
  const [stats, setStats] = useState(null);

  const helperText = useMemo(() => {
    if (mode === 'story') {
      return 'Storytelling mode uses your topic and story details to create narrated scenes.';
    }
    return 'Auto Trend mode can pick a live trend automatically when topic is empty.';
  }, [mode]);

  async function loadRuns() {
    const response = await fetch('/api/runs', { cache: 'no-store' });
    if (!response.ok) {
      throw new Error('Could not load recent runs.');
    }
    const data = await response.json();
    setRuns(data);
    if (!activeRun && data.length) {
      setActiveRun(data[0]);
    }
  }

  async function loadStats() {
    try {
      const response = await fetch('/api/stats', { cache: 'no-store' });
      if (response.ok) {
        const data = await response.json();
        setStats(data);
      }
    } catch (error) {
      console.error('Could not load stats:', error);
    }
  }

  async function generateVideo() {
    setIsGenerating(true);
    setStatus('Queued. The backend is preparing your video...');

    try {
      const response = await fetch('/api/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mode,
          topic: topic.trim() || null,
          story_prompt: storyPrompt.trim() || null,
          language,
          target_duration_seconds: targetDuration,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Video generation failed.');
      }

      if (!data.job_id) {
        throw new Error('Backend did not return a job id.');
      }

      await pollJob(data.job_id);
    } catch (error) {
      setStatus(error.message);
    } finally {
      setIsGenerating(false);
    }
  }

  async function pollJob(jobId) {
    for (let attempt = 0; attempt < 180; attempt += 1) {
      await new Promise((resolve) => setTimeout(resolve, 2500));
      const response = await fetch(`/api/jobs/${jobId}`, { cache: 'no-store' });
      const job = await response.json();

      if (!response.ok) {
        throw new Error(job.detail || 'Could not read job status.');
      }

      if (job.status === 'queued') {
        setStatus('Queued. Waiting for the video engine...');
      } else if (job.status === 'running') {
        setStatus('Rendering. Voiceover, captions, and video are being created...');
      } else if (job.status === 'complete') {
        setActiveRun(job);
        setStatus('Video generated successfully.');
        await loadRuns();
        return;
      } else if (job.status === 'failed') {
        throw new Error(job.error || 'Video job failed.');
      }
    }

    throw new Error('Video job is still running. Refresh Recent Runs in a moment.');
  }

  useEffect(() => {
    loadRuns().catch((error) => setStatus(error.message));
    loadStats();
  }, []);

  async function deleteRun(runId) {
    if (!confirm('Are you sure you want to delete this video?')) return;
    try {
      const response = await fetch(`/api/runs/${runId}`, { method: 'DELETE' });
      if (!response.ok) throw new Error('Could not delete run.');
      if (activeRun?.id === runId) setActiveRun(null);
      await loadRuns();
      setStatus('Video deleted successfully.');
    } catch (error) {
      setStatus(error.message);
    }
  }

  function downloadVideo(videoUrl, fileName) {
    const link = document.createElement('a');
    link.href = videoUrl;
    link.download = fileName || 'video.mp4';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  function copyToClipboard(text) {
    navigator.clipboard.writeText(text);
    setStatus('Copied to clipboard!');
    setTimeout(() => setStatus('Ready.'), 3000);
  }

  return (
    <main className="shell">
      <section className="creator">
        <aside className="panel controls">
          <div>
            <p className="eyebrow">AI Video Agent</p>
            <h1>Create a Short Video</h1>
            <p className="subtext">{helperText}</p>
          </div>

          <div className="segmented" aria-label="Video mode">
            <button
              className={mode === 'trend' ? 'active' : ''}
              type="button"
              onClick={() => setMode('trend')}
            >
              Auto Trend
            </button>
            <button
              className={mode === 'story' ? 'active' : ''}
              type="button"
              onClick={() => setMode('story')}
            >
              Storytelling
            </button>
          </div>

          <label>
            Topic
            <input
              value={topic}
              onChange={(event) => setTopic(event.target.value)}
              placeholder="A lonely robot learning friendship"
            />
          </label>

          <label>
            Story Details
            <textarea
              value={storyPrompt}
              onChange={(event) => setStoryPrompt(event.target.value)}
              placeholder="Describe the background story, character, tone, or key scenes."
              rows={7}
            />
          </label>

          <button className="primary" type="button" onClick={generateVideo} disabled={isGenerating}>
            {isGenerating ? 'Generating...' : 'Generate Video'}
          </button>

          <button
            className="secondary"
            type="button"
            onClick={() => setShowSettings(!showSettings)}
          >
            {showSettings ? 'Hide Settings ▲' : 'Show Settings ▼'}
          </button>

          {showSettings && (
            <div className="settings">
              <label>
                Language
                <select value={language} onChange={(e) => setLanguage(e.target.value)}>
                  <option value="en">English</option>
                  <option value="hi">Hindi</option>
                  <option value="es">Spanish</option>
                  <option value="fr">French</option>
                  <option value="de">German</option>
                  <option value="ja">Japanese</option>
                </select>
              </label>

              <label>
                Target Duration (seconds)
                <input
                  type="number"
                  min={15}
                  max={90}
                  value={targetDuration}
                  onChange={(e) => setTargetDuration(parseInt(e.target.value))}
                />
              </label>
            </div>
          )}

          {stats && (
            <div className="statsPanel">
              <h4>📊 Stats</h4>
              <div className="statRow">
                <span>Total Videos</span>
                <strong>{stats.total_videos}</strong>
              </div>
              <div className="statRow">
                <span>Trend / Story</span>
                <strong>{stats.trend_videos} / {stats.story_videos}</strong>
              </div>
              <div className="statRow">
                <span>Total Duration</span>
                <strong>{stats.total_duration_minutes}m</strong>
              </div>
              <div className="statRow">
                <span>Storage Used</span>
                <strong>{stats.total_size_mb}MB</strong>
              </div>
            </div>
          )}

          <p className="status">{status}</p>
        </aside>

        <section className="panel preview">
          <div className="previewTop">
            <div>
              <p className="eyebrow">Preview</p>
              <h2>{activeRun?.title || activeRun?.topic || 'No video yet'}</h2>
            </div>
            <div className="previewActions">
              {activeRun?.video_url && (
                <>
                  <button
                    className="secondary"
                    type="button"
                    onClick={() => downloadVideo(activeRun.video_url, `${activeRun.id}.mp4`)}
                  >
                    Download
                  </button>
                  <button
                    className="secondary"
                    type="button"
                    onClick={() => copyToClipboard(window.location.origin + activeRun.video_url)}
                  >
                    Copy Link
                  </button>
                </>
              )}
              {activeRun?.metadata_url ? (
                <a
                  className="secondary"
                  href={activeRun.metadata_url}
                  target="_blank"
                  rel="noreferrer"
                >
                  Metadata
                </a>
              ) : null}
            </div>
          </div>

          <div className="videoFrame">
            {activeRun?.video_url ? (
              <video key={activeRun.video_url} controls playsInline src={activeRun.video_url} />
            ) : (
              <div className="emptyVideo">Generated video preview appears here.</div>
            )}
          </div>

          <div className="history">
            <div className="historyTop">
              <h3>Recent Runs</h3>
              <button type="button" onClick={() => loadRuns().catch((error) => setStatus(error.message))}>
                Refresh
              </button>
            </div>

            <div className="runList">
              {runs.length ? (
                runs.map((run) => (
                  <div className="runItem" key={run.id}>
                    <button
                      className="run"
                      type="button"
                      onClick={() => setActiveRun(run)}
                    >
                      <span>
                        <strong>{run.title || run.topic || run.id}</strong>
                        <small>
                          {run.mode || 'trend'} · {run.topic || 'Untitled'}
                        </small>
                      </span>
                      <b>Open</b>
                    </button>
                    <button
                      className="deleteBtn"
                      type="button"
                      onClick={() => deleteRun(run.id)}
                      title="Delete"
                    >
                      ✕
                    </button>
                  </div>
                ))
              ) : (
                <p className="status">No generated videos yet.</p>
              )}
            </div>
          </div>
        </section>
      </section>
    </main>
  );
}
