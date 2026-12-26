import { getSchema } from '@tiptap/core';
import { portableTextToTiptap, tiptapToPortableText } from '../../../weixue-editor';
import { createPluginHostSync } from '../../../WeixueEditor/plugin';
import { createCorePlugin } from '../../../WeixueEditor/plugin/corePlugin';
import { getDefaultExtensions } from '../../../WeixueEditor';
import { createEmptyLayout } from '../protocol';
import { createFreeLayoutFixture } from './fixture';

/** 验证页专用；真实 schema 下检查保全，不以纯转换代替依赖缺失验证。 */
export async function runProtocolCases() {
  const cases: any[] = [];
  const fixture = createFreeLayoutFixture();
  const unknownVersion = structuredClone(fixture); unknownVersion[0]._version=2;
  const badNumber = structuredClone(fixture); badNumber[0].content[1].placement.xRatio='calc(1px)';
  const nested = structuredClone(fixture); nested[0].content.push(createEmptyLayout());
  const unknownChild = structuredClone(fixture); unknownChild[0].content.push({_type:'thirdPartyBlock',_key:'unknown-child',nested:{value:'keep'}});
  for (const [name,value] of [['unknown-version',unknownVersion],['invalid-value',badNumber],['nested-container',nested],['unknown-child',unknownChild],['empty-container',[createEmptyLayout()]]] as const) {
    const errors: any[] = [];
    const host = createPluginHostSync([createCorePlugin(getDefaultExtensions({enabledTools:['image','normalBlank','latexFormula']}))], {onError: error => errors.push(error.code)});
    try {
      const schema=getSchema(host.extensions.filter(extension => ['extension','node','mark'].includes(extension.type))); host.setAvailableNodeTypes(Object.keys(schema.nodes));
      const json=portableTextToTiptap(value,{host}); const doc=schema.nodeFromJSON(json); doc.check();
      cases.push({name,input:value,output:tiptapToPortableText(doc.toJSON(),{host}),errors});
    } finally { await host.destroy(); }
  }
  for (const missingImage of [true,false]) {
    const host=createPluginHostSync([createCorePlugin(getDefaultExtensions({enabledTools:[]}).filter(extension => !missingImage || extension.name !== 'image'))]);
    try {
      const schema=getSchema(host.extensions.filter(extension => ['extension','node','mark'].includes(extension.type))); host.setAvailableNodeTypes(Object.keys(schema.nodes));
      const json=portableTextToTiptap(fixture,{host}); const doc=schema.nodeFromJSON(json); doc.check();
      cases.push({name:missingImage?'missing-image':'tool-disabled',input:fixture,output:tiptapToPortableText(doc.toJSON(),{host})});
    } finally { await host.destroy(); }
  }
  const restoredHost=createPluginHostSync([createCorePlugin(getDefaultExtensions({enabledTools:['image','normalBlank','latexFormula']}))]);
  try {
    const schema=getSchema(restoredHost.extensions.filter(extension => ['extension','node','mark'].includes(extension.type)));
    restoredHost.setAvailableNodeTypes(Object.keys(schema.nodes));
    const canonical = (input: any) => tiptapToPortableText(schema.nodeFromJSON(portableTextToTiptap(input,{host:restoredHost})).toJSON(),{host:restoredHost});
    for (const item of cases) {
      item.expected=canonical(item.input); item.restored=canonical(item.output);
      if (['unknown-version','invalid-value','nested-container'].includes(item.name)) {item.rawExpected=item.input;item.rawPreserved=item.output;}
      if (item.name==='missing-image') {item.rawExpected=item.input[0].content[1];item.rawPreserved=item.output[0].content[1];}
      if (item.name==='unknown-child') {item.rawExpected=item.input[0].content.at(-1);item.rawPreserved=item.output[0].content.at(-1);}
    }
  } finally {await restoredHost.destroy();}
  return cases;
}
