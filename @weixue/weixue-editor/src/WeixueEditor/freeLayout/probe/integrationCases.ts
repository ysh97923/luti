import { createApp, defineComponent, h, nextTick, ref } from 'vue';
import { WeixueEditor, VirtualWeixueEditor, tiptapToPortableText, install } from '../../../weixue-editor';
import { WeixueRenderVue, WeixueRenderHtml, getEditorOriginContent } from '../../../render';
import { getGlobalConfig, provideGlobalConfig } from '../../../WeixueEditor/globalConfig';
import { createFreeLayoutFixture } from './fixture';

const tick = async () => {await nextTick();await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));};
export async function createIntegrationHarness() {
  const container=document.createElement('div');container.dataset.layoutIntegration='';container.style.width='800px';document.body.append(container);
  const fixture=createFreeLayoutFixture();
  const image=fixture[0].content.find((node:any)=>node._type==='freeLayoutImage').content[0];
  image.asset={_type:'reference',_ref:'fixture-asset',extra:'preserved'};image.caption='图中标记';
  image.blanks=[{_type:'imageBlank',_key:'region-key',id:'region-id',order:1,x:10,y:20,width:20,height:20,answer:'picture answer',acceptedAnswers:['picture']}];
  const first=fixture[0].content.find((node:any)=>node._key==='layout-paragraph-1');
  const second=fixture[0].content.find((node:any)=>node._key==='layout-paragraph-2');
  first.markDefs=[{_type:'link',_key:'shared-link',href:'https://example.com/first'}];first.children.unshift({_type:'span',text:'First scoped link ',marks:['shared-link']});
  second.markDefs=[{_type:'link',_key:'shared-link',href:'https://example.com/second'}];second.children.unshift({_type:'span',text:'Second scoped link ',marks:['shared-link']});
  first.children.push({_type:'dropdownBlank',_key:'dropdown-key',id:'dropdown-id'});
  first.markDefs.push({_type:'questionHighlight',_key:'highlight-id',id:'highlight-id'});
  first.children[0].marks.push('highlight-id');
  const dropdownBlanks={'dropdown-id':[{id:'choice-1',text:'Choice one'},{id:'choice-2',text:'Choice two'}]};
  const model=ref<any[]>(fixture),virtualModel=ref<any[]>([...structuredClone(fixture),{_type:'block',_key:'outside',style:'normal',markDefs:[],children:[{_type:'span',text:'Outside paragraph.',marks:[]}]}]);
  const normal=ref<any>(),virtual=ref<any>(),without=ref<any>();
  const responses=ref({'region-id':'initial answer'});
  const events:any={normal:[],virtual:[],clicks:[],answers:[]};
  const app=createApp(defineComponent({setup:()=>()=>h('div',[
    h('div',{'data-integration':'normal'},h(WeixueEditor,{ref:normal,modelValue:model.value,'onUpdate:modelValue':(value:any)=>model.value=value,enabledTools:['freeLayout','normalBlank','latexFormula','dropdownBlank','highlight'],dropdownBlanks,modelUpdateDelay:0,markersUpdateDelay:0,'onUpdate:markers':(value:any)=>events.normal.push(value),'onClick-node':(value:any)=>events.clicks.push(value)})),
    h('div',{'data-integration':'virtual'},h(VirtualWeixueEditor,{ref:virtual,modelValue:virtualModel.value,'onUpdate:modelValue':(value:any)=>virtualModel.value=value,enabledTools:['freeLayout','normalBlank','latexFormula','dropdownBlank','highlight'],dropdownBlanks,chunkSize:1,modelUpdateDelay:300,markersUpdateDelay:0,'onUpdate:markers':(value:any)=>events.virtual.push(value)})),
    h('div',{'data-integration':'without'},h(WeixueEditor,{ref:without,modelValue:fixture,modelUpdateDelay:0})),
    h('div',{'data-integration':'readonly'},h(WeixueRenderVue,{modelValue:model.value,dropdownBlanks,imageBlankMode:'answer',imageBlankResponses:responses.value,'onUpdate:imageBlankResponses':(value:any)=>{responses.value=value;events.answers.push(value);}})),
  ])}));
  app.mount(container);await tick();
  return {
    normal:()=>normal.value.getEditor(),virtual:()=>virtual.value,without:()=>without.value.getEditor(),events,
    snapshot:()=>({normal:JSON.parse(JSON.stringify(model.value)),virtual:JSON.parse(JSON.stringify(virtualModel.value)),normalMarkers:JSON.parse(JSON.stringify(events.normal.at(-1))),virtualMarkers:JSON.parse(JSON.stringify(events.virtual.at(-1)))}),
    roundtrip:()=>tiptapToPortableText(normal.value.getEditor().getJSON(),{}),
    responses:()=>responses.value,
    html:()=>WeixueRenderHtml(model.value,{}),origin:()=>getEditorOriginContent(model.value,{}),
    external:async()=>{virtual.value.getActiveEditor()?.commands.blur();await tick();virtualModel.value=[{_type:'block',_key:'external',style:'normal',markDefs:[],children:[{_type:'span',text:'External update',marks:[]}]}];await tick();},
    destroy:()=>{app.unmount();container.remove();},
  };
}

export async function runUploadCases() {
  const original=getGlobalConfig();const cases:any[]=[];
  try {
    for(const source of ['props','global']) {
      const root=document.createElement('div');root.style.width='800px';document.body.append(root);
      const fixture=createFreeLayoutFixture();const image=fixture[0].content.find((node:any)=>node._type==='freeLayoutImage').content[0];image.src=null;
      const editorRef=ref<any>();const requests:any[]=[];let complete:((value:any)=>void)|undefined,fail:((reason:any)=>void)|undefined;
      const uploadHandler=(file:File,options:any)=>{requests.push({name:file.name,options});return new Promise<any>((resolve,reject)=>{complete=resolve;fail=reject;});};
      const app=createApp({render:()=>h(WeixueEditor,{ref:editorRef,modelValue:fixture,enabledTools:['freeLayout'],...(source==='props'?{uploadHandler,uploadPath:'props-layout'}:{})})});
      if(source==='global')install(app,{uploadHandler,uploadPath:'global-layout'});
      app.mount(root);await tick();
      const start=()=>{const input=root.querySelector('input[type=file]') as HTMLInputElement;const data=new DataTransfer();data.items.add(new File(['<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"></svg>'],'fixture.svg',{type:'image/svg+xml'}));input.files=data.files;input.dispatchEvent(new Event('change',{bubbles:true}));};
      const status=()=>{let value:any;editorRef.value.getEditor().state.doc.descendants((node:any)=>{if(node.type.name==='image')value=node.attrs;});return value;};
      try {
        start();await tick();const uploading=status()?.status;
        fail?.(new Error('fixture failure'));await tick();const failed=status()?.status;
        start();await tick();complete?.({url:new URL('./landscape.svg',import.meta.url).href,asset:{_ref:'uploaded-layout-asset'}});await tick();const success=status();
        // 再次上传时删除整个容器，异步回调不能恢复已删除内容。
        const e=editorRef.value.getEditor();let imagePos=0;e.state.doc.descendants((n:any,p:number)=>{if(n.type.name==='image')imagePos=p;});
        e.view.dispatch(e.state.tr.setNodeMarkup(imagePos,undefined,{...e.state.doc.nodeAt(imagePos).attrs,src:null,status:'idle'}));await tick();
        start();await tick();e.view.dispatch(e.state.tr.delete(0,e.state.doc.firstChild.nodeSize));
        complete?.({url:new URL('./landscape.svg',import.meta.url).href});await tick();
        cases.push({source,requests,uploading,failed,success,afterDelete:e.getJSON()});
      } finally {app.unmount();root.remove();}
    }
  } finally {provideGlobalConfig(original);}
  return cases;
}
