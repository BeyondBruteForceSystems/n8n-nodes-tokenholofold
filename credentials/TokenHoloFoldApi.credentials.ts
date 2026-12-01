import { ApplicationError } from 'n8n-workflow';
import type {
	ICredentialDataDecryptedObject,
	IHttpRequestOptions,
	ICredentialTestRequest,
	ICredentialType,
	Icon,
	INodeProperties,
} from 'n8n-workflow';

export class TokenHoloFoldApi implements ICredentialType {
	name = 'tokenHoloFoldApi';
	displayName = 'TokenHoloFold API';
	icon: Icon = { light: 'file:../icons/bbf.svg', dark: 'file:../icons/bbf.svg' };
	documentationUrl = 'https://beyondbruteforce.com/tokenholofold/evaluate/';
	properties: INodeProperties[] = [
		{
			displayName: 'Service Origin',
			name: 'serviceOrigin',
			type: 'string',
			default: 'http://127.0.0.1:8764',
			placeholder: 'http://127.0.0.1:8764',
			noDataExpression: true,
			required: true,
			description: 'Origin supplied by your TokenHoloFold operator. Remote connections require HTTPS.',
		},
		{
			displayName: 'Trial Key',
			name: 'apiKey',
			type: 'string',
			typeOptions: { password: true },
			default: '',
			required: true,
		},
	];
	async authenticate(
		credentials: ICredentialDataDecryptedObject,
		requestOptions: IHttpRequestOptions,
	): Promise<IHttpRequestOptions> {
		const origin = new URL(String(credentials.serviceOrigin));
		const localHttp = origin.protocol === 'http:' && ['localhost', '127.0.0.1', '[::1]'].includes(origin.hostname);
		if ((!localHttp && origin.protocol !== 'https:') || origin.username || origin.password ||
			origin.pathname !== '/' || origin.search || origin.hash) {
			throw new ApplicationError('Use the HTTPS service origin or the local pilot address.');
		}
		const target = new URL(requestOptions.url, origin);
		if (target.origin !== origin.origin) {
			throw new ApplicationError('The request must use the configured TokenHoloFold service.');
		}
		return {
			...requestOptions,
			disableFollowRedirect: true,
			headers: { ...requestOptions.headers, Authorization: 'Bearer ' + credentials.apiKey },
		};
	}
	test: ICredentialTestRequest = {
		request: {
			baseURL: '={{$credentials.serviceOrigin}}',
			url: '/v1/statement',
			method: 'GET',
			disableFollowRedirect: true,
		},
	};
}
