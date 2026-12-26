/*
 * @Description: 附件阿里云OSS上传
 */
import { v4 as uuidv4 } from "uuid";
import axios from "axios";

type ProgressCallback = (data: { percent: number }) => void;
type SuccessCallback = (res: {
  attachment?: string;
  aliyunAddress?: string;
  host?: string;
  url?: string;
}) => void;
type ErrorCallback = (err: any) => void;
/**
 * @description: 文件附件上传
 * @param {Object} options - 上传配置
 * @param {File} options.file - 文件raw对象
 * @param {string} options.type - 文件类型，默认为'image'
 * @param {string} options.api - 获取签名的API地址
 * @param {string} options.path - 上传路径（可选，由外部父页面传入，会覆盖默认路径）
 * @param {Function} options.successCallback - 成功的回调函数
 * @param {Function} options.errCallBack - 错误的回调函数
 * @param {Function} options.progressCallback - 上传进度的回调函数
 */
export async function aliossUpload({
  file,
  type = "image",
  api = "",
  path = null, // 新增：外部传入的路径参数
  successCallback = (() => {}) as SuccessCallback,
  errCallBack = (() => {}) as ErrorCallback,
  progressCallback = (() => {}) as ProgressCallback,
}: {
  file: any;
  type?: string;
  api?: string;
  path?: string | null;
  successCallback?: SuccessCallback;
  errCallBack?: ErrorCallback;
  progressCallback?: ProgressCallback;
}): Promise<void> {
  let fileName = file.name;
  // 如果外部传入了path，则使用外部path；否则使用默认路径
  const defaultPathMap: Record<string, string> = {
    image: "show/images",
    audio: "show/audios",
    video: "show/videos",
  };
  var uploadPath = path || defaultPathMap[type] || "show/files";

  axios
    .get(api, {
      params: {
        path: uploadPath,
      },
    })
    .then((res) => {
      let obj = res.data.data;

      const config: any = {
        host: obj.host,
        policy: obj.policy,
        x_oss_signature_version: obj.x_oss_signature_version,
        x_oss_credential: obj.x_oss_credential,
        x_oss_date: obj.x_oss_date,
        x_oss_signature: obj.x_oss_signature,
        security_token: obj.security_token,
        dir: obj.dir,
      };

      const fd = new FormData();
      const uuid = uuidv4() + "." + fileName.split(".").pop();
      const key = config.dir + "/" + uuid;

      fd.append("key", key);

      fd.append("policy", config.policy);
      fd.append("x-oss-signature-version", config.x_oss_signature_version);
      fd.append("x-oss-credential", config.x_oss_credential);
      fd.append("x-oss-date", config.x_oss_date);
      fd.append("x-oss-signature", config.x_oss_signature);

      // 注意：后端返回的是 security_token，但 OSS 表单字段必须是 x-oss-security-token
      fd.append("x-oss-security-token", config.security_token);
      fd.append("success_action_status", "200"); // 让 OSS 返回 200 而不是 204
      fd.append("file", file); // 必须放最后

      // 修复协议问题（兼容 HTTPS）
      if (config.host.startsWith("http:")) {
        const protocol = window.location.protocol || "http:";
        const subUrl = config.host.substring(5);
        config.host = protocol + subUrl;
      }

      axios({
        url: config.host,
        method: "POST",
        data: fd,
        withCredentials: false,
        processData: false,
        cache: false,
        contentType: false,
        onUploadProgress: function (progressEvent: any) {
          if (progressEvent.lengthComputable) {
            let percent =
              ((progressEvent.loaded / progressEvent.total) * 100) | 0;
            progressCallback({ percent: percent });
          }
        },
      })
        .then(() => {
          let size =
            file.size > 1000000
              ? parseFloat(file.size / 1000000 + "").toFixed(2) + "M"
              : parseFloat(file.size / 1000 + "").toFixed(2) + "KB";
          successCallback({
            attachment: fileName,
            aliyunAddress: key,
            host: obj["host"],
            url: obj["host"] + "/" + key,
          });
        })
        .catch((err) => {
          errCallBack(err);
        });
    });
}
