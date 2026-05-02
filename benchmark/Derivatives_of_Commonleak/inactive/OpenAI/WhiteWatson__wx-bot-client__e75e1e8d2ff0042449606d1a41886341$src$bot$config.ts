export const chatGptConfig = {
  APIKey: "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",
  temperature: 1,
};

export const appPuppetList = {
  wechat: {
    puppet: "wechaty-puppet-official-account",
  },
  wecom: {
    puppet: "wechaty-plugin-wecom",
  },
};

export const setApiKey = (apiKey: string) => {
  chatGptConfig.APIKey = apiKey;
  console.log('APIKey 更新成功');
};
