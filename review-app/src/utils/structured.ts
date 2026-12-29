export const NON_ANSWERABLE_TYPES = new Set(['question_stem', 'material'])

export function isCountableItem(sq: any): boolean {
  if (!sq || typeof sq !== 'object') return false
  if (NON_ANSWERABLE_TYPES.has(sq.type_code)) return false
  if (sq.question_count != null && Number(sq.question_count) <= 0) return false
  return true
}

export function getCountableItems(itemList: any[] = []): any[] {
  return (itemList || []).filter(isCountableItem)
}

export function getSourceQuestionRange(item: any) {
  return (
    item?.exercise?.attribute?.source_question_range ||
    item?.attribute?.source_question_range ||
    item?.question_range ||
    null
  )
}

export function formatSourceRange(range: any): string {
  if (!range) return ''
  const start = range.question_start
  const end = range.question_end
  if (start == null || start === '' || end == null || end === '') return ''
  const rangeLabel = String(start) === String(end) ? String(start) : `${start}–${end}`
  const sectionLabel = range.section_name ? String(range.section_name) : 'Section'
  const sectionText = range.section_number ? ` ${sectionLabel} ${range.section_number}` : ''
  return `${rangeLabel}${sectionText}`
}

export function getSubTypeLabel(typeCode: string): string {
  switch (typeCode) {
    case 'single_choice':
      return '单选'
    case 'multiple_choice':
      return '多选'
    case 'fill_blank':
      return '填空'
    case 'short_answer':
      return '简答'
    case 'question_stem':
      return '分组题干'
    case 'material':
      return '小题素材'
    default:
      return typeCode || '小问'
  }
}

export interface StructuredDisplayRow {
  kind: 'material' | 'question_stem' | 'sub'
  index: number
  seq: number
  materialNo?: number
  indentLevel: number
  ownLabel: string
  fullLabel: string
  materialLabels: string[]
  item: any
}

export function buildStructuredDisplayList(itemList: any[] = []): StructuredDisplayRow[] {
  const rows: StructuredDisplayRow[] = []
  const matLabelById = new Map<number, string>()
  const matLabelByKey = new Map<string, string>()
  const stemRowById = new Map<number, StructuredDisplayRow>()
  const stemRowByKey = new Map<string, StructuredDisplayRow>()

  let matNo = 0
  for (const sq of itemList || []) {
    if (sq?.type_code !== 'material') continue
    matNo += 1
    const lbl = `素材 ${matNo}`
    if (sq.id) matLabelById.set(Number(sq.id), lbl)
    if (sq.item_key) matLabelByKey.set(String(sq.item_key), lbl)
  }

  const resolveMatLabels = (sq: any, inherited: string[] = []): string[] => {
    const out = [...inherited]
    const seen = new Set(out)
    for (const id of sq?.material_item_ids || []) {
      const l = matLabelById.get(Number(id))
      if (l && !seen.has(l)) {
        seen.add(l)
        out.push(l)
      }
    }
    for (const k of sq?.material_keys || []) {
      const l = matLabelByKey.get(String(k))
      if (l && !seen.has(l)) {
        seen.add(l)
        out.push(l)
      }
    }
    return out
  }

  const findParent = (sq: any): StructuredDisplayRow | undefined => {
    const pid = Number(sq?.parent_id || 0)
    if (pid > 0 && stemRowById.has(pid)) return stemRowById.get(pid)
    const pk = sq?.parent_key ? String(sq.parent_key) : ''
    if (pk && stemRowByKey.has(pk)) return stemRowByKey.get(pk)
    return undefined
  }

  let curMatNo = 0
  let seq = 0
  ;(itemList || []).forEach((sq, index) => {
    if (!sq || typeof sq !== 'object') return
    if (sq.type_code === 'material') {
      curMatNo += 1
      rows.push({
        kind: 'material',
        index,
        seq: 0,
        materialNo: curMatNo,
        indentLevel: 0,
        ownLabel: '',
        fullLabel: '',
        materialLabels: [],
        item: sq,
      })
      return
    }

    const parent = findParent(sq)
    const parentHasLabel = Boolean(parent && parent.ownLabel)
    const indentLevel = parent ? parent.indentLevel + (parentHasLabel ? 1 : 0) : 0
    const ownLabel = String(sq.label || '').trim()
    const fullLabel = `${parent?.fullLabel || ''}${ownLabel}`
    const materialLabels = resolveMatLabels(sq, parent?.materialLabels || [])

    if (sq.type_code === 'question_stem') {
      const row: StructuredDisplayRow = {
        kind: 'question_stem',
        index,
        seq: 0,
        indentLevel,
        ownLabel,
        fullLabel,
        materialLabels,
        item: sq,
      }
      if (sq.id) stemRowById.set(Number(sq.id), row)
      if (sq.item_key) stemRowByKey.set(String(sq.item_key), row)
      rows.push(row)
      return
    }

    seq += 1
    rows.push({
      kind: 'sub',
      index,
      seq,
      indentLevel,
      ownLabel,
      fullLabel,
      materialLabels,
      item: sq,
    })
  })

  return rows
}

export function cleanSubItemForExport(sq: any) {
  if (!sq || typeof sq !== 'object') return sq
  if (sq.type_code === 'material') {
    const {
      relationTags,
      label,
      options,
      blanks,
      answer,
      analysis,
      full_score,
      marking_points,
      material_item_ids,
      material_keys,
      parent_id,
      parent_key,
      question_count,
      answer_provenance,
      ...rest
    } = sq
    if (!rest.id) delete rest.id
    return rest
  }
  if (sq.type_code === 'question_stem') {
    const {
      relationTags,
      options,
      blanks,
      answer,
      analysis,
      full_score,
      marking_points,
      question_count,
      answer_provenance,
      ...rest
    } = sq
    if (!rest.id) delete rest.id
    return rest
  }
  const { relationTags, question_count, ...rest } = sq
  return rest
}
