import type { ParagraphNumberAppearance } from './paragraphNumber';
import type { FreeLayoutContainer, FreeLayoutImage } from '../freeLayout/protocol';
/**
 * HOOPERITS CMS - Portable Text Types
 *
 * TypeScript interfaces for Portable Text content structure.
 * Follows the Portable Text specification with extensions for custom blocks.
 */

import type { QuestionSequenceVariant } from "./questionSequence";

// =============================================================================
// Base Types
// =============================================================================

/**
 * Base interface for all block types
 */
export interface PortableTextBlockBase {
  /** Unique identifier for this block */
  _key: string;
  /** Block type - 'block' for text, or custom type name */
  _type: string;
}

/**
 * Block styles for text blocks
 */
export type PortableTextBlockStyle =
  | 'normal'
  | 'h1'
  | 'h2'
  | 'h3'
  | 'h4'
  | 'h5'
  | 'h6'
  | 'blockquote';

/**
 * List item types
 */
export type PortableTextListType = 'bullet' | 'number';

// =============================================================================
// Mark Types
// =============================================================================

/**
 * Base interface for all mark definitions
 */
export interface PortableTextMarkDefBase {
  /** Unique key referenced in span.marks */
  _key: string;
  /** Mark type */
  _type: string;
}

/**
 * Link annotation
 */
export interface PortableTextLinkMarkDef extends PortableTextMarkDefBase {
  _type: 'link';
  /** Target URL */
  href: string;
  /** Optional link title for accessibility */
  title?: string;
  /** Open in new tab */
  blank?: boolean;
}

/**
 * Internal document reference
 */
export interface PortableTextReferenceMarkDef extends PortableTextMarkDefBase {
  _type: 'internalLink';
  /** Referenced document ID */
  reference: {
    _type: 'reference';
    _ref: string;
  };
}

/**
 * Custom annotation (comments, highlights, etc.)
 */
export interface PortableTextCustomMarkDef extends PortableTextMarkDefBase {
  _type: string;
  /** Custom fields defined by annotation schema */
  [key: string]: unknown;
}

/**
 * Union type for all mark definitions
 */
export type PortableTextMarkDef =
  | PortableTextLinkMarkDef
  | PortableTextReferenceMarkDef
  | PortableTextCustomMarkDef;

// =============================================================================
// Inline Types
// =============================================================================

/**
 * Text span with optional marks/decorators
 */
export interface PortableTextSpan {
  _key: string;
  _type: 'span';
  /** The text content */
  text: string;
  /**
   * Applied marks - can be:
   * - Decorator names: 'strong', 'em', 'underline', 'strike', 'code'
   * - Mark definition keys referencing markDefs
   */
  marks: string[];
}

/**
 * Inline object (mentions, variables, etc.)
 */
export interface PortableTextInlineObject {
  _key: string;
  _type: string;
  /** Custom fields defined by inline object schema */
  [key: string]: unknown;
}

export interface PortableTextLatexFormula extends PortableTextInlineObject {
  _type: 'latexFormula';
  latex: string;
  marks?: string[];
  displayMode?: 'inline' | 'block';
  subject?: 'math' | 'physics' | 'chem';
  title?: string;
  source?: 'manual' | 'template' | 'ocr' | 'ai';
  styles?: {
    fontSize?: number;
    color?: string;
    textAlign?: 'left' | 'center' | 'right';
  };
}

/** Inline question sequence marker whose displayed values come from the host question source. */
export interface PortableTextQuestionSequence extends PortableTextInlineObject {
  _type: 'questionSequence';
  variant: QuestionSequenceVariant;
}

/** 流程图中的单个步骤，内容与普通文本块一致但只允许内联对象。 */
export interface PortableTextFlowChartStep extends PortableTextBlockBase {
  _type: 'flowChartStep';
  children: PortableTextChild[];
  markDefs: PortableTextMarkDef[];
}

/** 从上到下排列的流程图块。 */
export interface PortableTextFlowChart extends PortableTextBlockBase {
  _type: 'flowChart';
  direction: 'topToBottom';
  steps: PortableTextFlowChartStep[];
}

/**
 * Union type for all inline content
 */
export type PortableTextChild =
  | PortableTextSpan
  | PortableTextLatexFormula
  | PortableTextQuestionSequence
  | PortableTextInlineObject;

// =============================================================================
// Built-in Block Types (T012)
// =============================================================================

/**
 * Reference to a media asset
 */
export interface PortableTextAssetReference {
  _type: 'reference';
  _ref: string;
}

/**
 * Image block
 */
export interface ImageBlock extends PortableTextBlockBase {
  _type: 'image';
  /** Reference to Media entity */
  asset: PortableTextAssetReference;
  /** Alternative text for accessibility */
  alt?: string;
  /** Optional caption */
  caption?: string;
  /** Alignment */
  alignment?: 'left' | 'center' | 'right';
  /** Interactive blank regions overlaid on the image */
  blanks?: ImageBlankRegion[];
}

export interface ImageBlankRegion {
  _type?: 'imageBlank';
  _key: string;
  id: string;
  order: number;
  x: number;
  y: number;
  width: number;
  height: number;
  answer?: string;
  acceptedAnswers?: string[];
}

/**
 * Audio block
 */
export interface AudioBlock extends PortableTextBlockBase {
  _type: 'audio';
  /** Audio URL */
  src?: string;
  /** Reference to Media entity if uploaded */
  asset?: PortableTextAssetReference;
  /** Original uploaded file name */
  fileName?: string;
  /** MIME type */
  mimeType?: string;
  /** File size in bytes */
  size?: number;
  /** Alignment */
  alignment?: 'left' | 'center' | 'right';
  /** Display width */
  width?: string | number;
}

/**
 * Video block
 */
export interface VideoBlock extends PortableTextBlockBase {
  _type: 'video';
  /** Video source type */
  source: 'upload' | 'youtube' | 'vimeo' | 'url';
  /** Uploaded or external video URL */
  src?: string;
  /** Reference to Media entity if uploaded */
  asset?: PortableTextAssetReference;
  /** External URL if embedded */
  url?: string;
  /** Poster image URL */
  poster?: string;
  /** Optional caption */
  caption?: string;
  /** Alignment */
  alignment?: 'left' | 'center' | 'right';
  /** Display width */
  width?: string | number;
  /** Display height */
  height?: string | number;
  /** Original uploaded file name */
  fileName?: string;
  /** MIME type */
  mimeType?: string;
  /** File size in bytes */
  size?: number;
}

/**
 * Quote block (extended blockquote)
 */
export interface QuoteBlock extends PortableTextBlockBase {
  _type: 'quote';
  /** Quote text (can contain inline formatting) */
  children: PortableTextChild[];
  /** Mark definitions for the quote content */
  markDefs: PortableTextMarkDef[];
  /** Attribution/source */
  attribution?: string;
  /** URL to source */
  source?: string;
}

// =============================================================================
// Text Block Types
// =============================================================================

/**
 * Standard text block (paragraphs, headings, quotes, lists)
 */
export interface PortableTextTextBlock extends PortableTextBlockBase {
  /** 手工输入的段落序号，保留原格式，不自动重排。 */
  paragraphNumber?: string;
  /** 仅作用于编号的外观。 */
  paragraphNumberStyle?: ParagraphNumberAppearance;
  layoutParagraph?: {spaceBefore:number;leftIndent:number;verticalAlign?:'top'|'middle'|'bottom'};
  _type: 'block';
  /** Visual style: 'normal', 'h1'-'h6', 'blockquote' */
  style: PortableTextBlockStyle;
  /** List item type if this block is part of a list */
  listItem?: PortableTextListType;
  /** Nesting level for lists (1-based) */
  level?: number;
  /** Inline content (text spans and inline objects) */
  children: PortableTextChild[];
  /** Annotation definitions referenced by spans */
  markDefs: PortableTextMarkDef[];
}

/**
 * Custom block (user-defined)
 */
export interface PortableTextCustomBlock extends PortableTextBlockBase {
  _type: string;
  /** Custom fields defined by block schema */
  [key: string]: unknown;
}

// =============================================================================
// Block Union Type
// =============================================================================

/**
 * Union type for all block types
 * Includes text blocks, built-in blocks, and custom blocks
 */
export type PortableTextBlock =
  | PortableTextTextBlock
  | FreeLayoutContainer
  | FreeLayoutImage
  | PortableTextFlowChart
  | ImageBlock
  | AudioBlock
  | VideoBlock
  | QuoteBlock
  | PortableTextCustomBlock;

// =============================================================================
// Content Type
// =============================================================================

/**
 * Root content structure - array of blocks
 */
export type PortableTextContent = PortableTextBlock[];

// =============================================================================
// Built-in Inline Objects (T013)
// =============================================================================

/**
 * Mention inline object
 */
export interface MentionInline extends PortableTextInlineObject {
  _type: 'mention';
  /** Referenced document */
  reference: {
    _type: 'reference';
    _ref: string;
    _contentType: string;
  };
  /** Cached display name (for offline rendering) */
  displayName?: string;
}

/**
 * Variable inline object
 */
export interface VariableInline extends PortableTextInlineObject {
  _type: 'variable';
  /** Variable identifier */
  name: string;
  /** Default value if variable not resolved */
  fallback?: string;
}

// =============================================================================
// Type Guards
// =============================================================================

/**
 * Check if a block is a text block
 */
export function isTextBlock(block: PortableTextBlock): block is PortableTextTextBlock {
  return block._type === 'block';
}

/**
 * Check if a child is a span
 */
export function isSpan(child: PortableTextChild): child is PortableTextSpan {
  return child._type === 'span';
}

/**
 * Check if a child is an inline object
 */
export function isInlineObject(child: PortableTextChild): child is PortableTextInlineObject {
  return child._type !== 'span';
}

/**
 * Check if a block is a list item
 */
export function isListItem(block: PortableTextBlock): boolean {
  return isTextBlock(block) && !!block.listItem;
}

/**
 * Check if a block is an image block
 */
export function isImageBlock(block: PortableTextBlock): block is ImageBlock {
  return block._type === 'image';
}

/**
 * Check if a block is an audio block
 */
export function isAudioBlock(block: PortableTextBlock): block is AudioBlock {
  return block._type === 'audio';
}

/**
 * Check if a block is a video block
 */
export function isVideoBlock(block: PortableTextBlock): block is VideoBlock {
  return block._type === 'video';
}

/**
 * Check if a block is a quote block
 */
export function isQuoteBlock(block: PortableTextBlock): block is QuoteBlock {
  return block._type === 'quote';
}

/**
 * Check if a mark is a link
 */
export function isLinkMark(mark: PortableTextMarkDef): mark is PortableTextLinkMarkDef {
  return mark._type === 'link';
}
