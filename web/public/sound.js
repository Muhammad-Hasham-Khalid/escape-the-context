// Plays the sounds that the game asks for. They are all effects: clicks, steps, static, a phone bell. There is no music.

const MASTER_VOLUME = 0.6;
const NOISE_SECONDS = 2;
/** The bell of an old phone rattles twenty times a second, in two short rings. */
const RING_STARTS = [0, 0.6];
const HITS_IN_RING = 8;
const HIT_SECONDS = 0.05;

/** The recorded sounds are from Kenney's Interface Sounds. */
const FILES = { click: 0.8, send: 0.9, open: 0.5, close: 0.5, note: 0.7, glitch: 0.4 };

/** The order of `ALL_SOUNDS` in web/sounds.blood. */
const PLAYERS = [
  (tools) => tools.recording("click"),
  (tools) => tools.recording("send"),
  (tools) => tools.recording("open"),
  (tools) => tools.recording("close"),
  (tools) => tools.burst({ seconds: 0.05, frequency: 420, volume: 0.35 }),
  (tools) => tools.burst({ seconds: 0.22, frequency: 110, volume: 1.4, type: "lowpass" }),
  (tools) => tools.recording("glitch"),
  (tools) => tools.hum({ from: 210, to: 30, seconds: 0.8, volume: 0.7 }),
  ringPhone,
  (tools) => tools.hum({ from: 55, to: 48, seconds: 0.9, volume: 0.9 }),
  (tools) => tools.recording("note"),
];

function ringPhone({ burst }) {
  for (const start of RING_STARTS) {
    for (let hit = 0; hit < HITS_IN_RING; hit += 1) {
      const delay = start + hit * HIT_SECONDS;
      burst({ delay, seconds: 0.09, frequency: 2100, volume: 0.5 });
      burst({ delay, seconds: 0.07, frequency: 3700, volume: 0.3 });
    }
  }
}

async function loadFile(name) {
  const response = await fetch(`${name}.mp3`);
  if (!response.ok) throw new Error(`${name}.mp3 gave status ${response.status}`);
  return response.arrayBuffer();
}

function createNoise(context) {
  const noise = context.createBuffer(1, context.sampleRate * NOISE_SECONDS, context.sampleRate);
  const samples = noise.getChannelData(0);
  for (let index = 0; index < samples.length; index += 1) samples[index] = Math.random() * 2 - 1;
  return noise;
}

/** A volume that dies away, already connected to the speakers. */
function createFade(context, output, { startAt, seconds, volume }) {
  const gain = new GainNode(context, { gain: volume });
  gain.gain.setValueAtTime(volume, startAt);
  gain.gain.exponentialRampToValueAtTime(0.001, startAt + seconds);
  gain.connect(output);
  return gain;
}

function createTools(context, output, recordings) {
  const noise = createNoise(context);
  return {
    async recording(name) {
      const buffer = await recordings.get(name);
      // Its file is missing. The game goes on without it.
      if (!buffer) return;
      const gain = new GainNode(context, { gain: FILES[name] });
      gain.connect(output);
      const source = new AudioBufferSourceNode(context, { buffer });
      source.connect(gain);
      source.start();
    },
    burst({ delay = 0, seconds, frequency, volume, type = "bandpass" }) {
      const startAt = context.currentTime + delay;
      const source = new AudioBufferSourceNode(context, { buffer: noise });
      source
        .connect(new BiquadFilterNode(context, { type, frequency, Q: 1 }))
        .connect(createFade(context, output, { startAt, seconds, volume }));
      source.start(startAt, Math.random());
      source.stop(startAt + seconds);
    },
    hum({ from, to, seconds, volume }) {
      const startAt = context.currentTime;
      const source = new OscillatorNode(context, { type: "sawtooth", frequency: from });
      source.frequency.linearRampToValueAtTime(to, startAt + seconds);
      source
        .connect(new BiquadFilterNode(context, { type: "lowpass", frequency: 260 }))
        .connect(createFade(context, output, { startAt, seconds, volume }));
      source.start(startAt);
      source.stop(startAt + seconds);
    },
  };
}

export function createSound() {
  const files = Object.keys(FILES).map((name) => ({ name, loading: loadFile(name) }));
  // A file that fails is reported once, when it is decoded.
  for (const { loading } of files) loading.catch(() => undefined);
  let context;
  let tools;

  async function decode(name, loading) {
    try {
      return await context.decodeAudioData(await loading);
    } catch (error) {
      console.warn(`The sound ${name} could not be loaded.`, error);
      return undefined;
    }
  }

  return {
    /** Browsers allow sound only after a tap or a key. Call this inside of each one. */
    unlock() {
      if (context) {
        if (context.state === "suspended") context.resume();
        return;
      }
      context = new AudioContext();
      const output = new GainNode(context, { gain: MASTER_VOLUME });
      output.connect(context.destination);
      const recordings = new Map(files.map(({ name, loading }) => [name, decode(name, loading)]));
      tools = createTools(context, output, recordings);
    },
    /** `number` starts at 0. */
    play(number) {
      if (tools) PLAYERS[number]?.(tools);
    },
  };
}
