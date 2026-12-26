import {z} from 'zod';

export const COMPONENT_NAMES = [
  'DirectOpener',
  'ChapterHeader',
  'RuleContrastDiff',
  'LogicArrowVenn',
  'StepMathBoard',
  'GeoGraphCanvas',
  'LiveTraceTable',
  'DataFilterCard',
  'ThreeStageModel',
  'XRaySnippetBox',
  'QuickCheckBar',
  'EndCard',
] as const;

export type ComponentName = (typeof COMPONENT_NAMES)[number];

export const SubFormatSchema = z.enum([
  'V1A',
  'V1B',
  'V2A',
  'V2B',
  'V3',
  'V4A',
  'V4B',
]);

export const ModifierSchema = z.enum([
  'VISUAL_FIRST',
  'BILINGUAL_EN',
  'MINI_MATRIKS',
]);

export const SfxEventSchema = z.object({
  name: z.string(),
  at_sec: z.number().nonnegative().optional(),
  volume: z.number().min(0.05).max(0.25).optional(),
});

export const SfxFieldSchema = z.union([
  z.string(),
  SfxEventSchema,
  z.array(z.union([z.string(), SfxEventSchema])),
]);

export const BlockSchema = z.object({
  id: z.string().min(1),
  start_sec: z.number().nonnegative(),
  end_sec: z.number().positive(),
  chapter_label: z.string().default(''),
  component: z.enum(COMPONENT_NAMES),
  sfx: SfxFieldSchema.optional(),
  reveal_steps: z.array(z.number()).default([]),
  props: z
    .object({
      raw_svg: z.string().optional(),
    })
    .passthrough()
    .default({}),
});

export const SceneSchema = z
  .object({
    episode_id: z.string().min(1),
    sub_format: SubFormatSchema.default('V1A'),
    modifiers: z.array(ModifierSchema).default([]),
    judul: z.string().min(1).max(80),
    audio_src: z.string().optional(),
    bgm_src: z.string().optional(),
    total_duration_sec: z.number().positive(),
    blocks: z.array(BlockSchema).min(1),
  })
  .superRefine((data, ctx) => {
    for (let i = 0; i < data.blocks.length; i++) {
      const b = data.blocks[i];
      if (b.end_sec <= b.start_sec) {
        ctx.addIssue({
          code: z.ZodIssueCode.custom,
          message: `Block "${b.id}": end_sec (${b.end_sec}) must be greater than start_sec (${b.start_sec})`,
          path: ['blocks', i, 'end_sec'],
        });
      }
      if (i > 0) {
        const prev = data.blocks[i - 1];
        if (b.start_sec < prev.end_sec - 0.05) {
          ctx.addIssue({
            code: z.ZodIssueCode.custom,
            message: `Block "${b.id}" overlaps previous block "${prev.id}"`,
            path: ['blocks', i, 'start_sec'],
          });
        }
      }
    }
  });

export type SceneData = z.infer<typeof SceneSchema>;
export type SceneBlock = z.infer<typeof BlockSchema>;
export type SfxEvent = z.infer<typeof SfxEventSchema>;

export const ALLOWED_SFX = [
  'sfx_chime',
  'sfx_cross',
  'sfx_pop',
  'sfx_swipe',
  'sfx_tick',
  'sfx_whoosh',
] as const;

export function normalizeSfxFile(rawName: string): string | null {
  const cleaned = rawName
    .trim()
    .toLowerCase()
    .replace(/^public\//, '')
    .replace(/^sfx\//, '')
    .replace(/\.wav$/, '');
  const matched = ALLOWED_SFX.find((name) => name === cleaned);
  return matched ? `sfx/${matched}.wav` : null;
}

export function clampSfxVolume(raw?: number): number {
  if (typeof raw !== 'number' || Number.isNaN(raw)) {
    return 0.14;
  }
  return Math.max(0.12, Math.min(0.16, raw));
}
