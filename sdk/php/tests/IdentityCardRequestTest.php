<?php

declare(strict_types=1);

namespace PrymeStudy\Connect\Tests;

use GuzzleHttp\Client;
use GuzzleHttp\Handler\MockHandler;
use GuzzleHttp\HandlerStack;
use GuzzleHttp\Middleware;
use GuzzleHttp\Psr7\Response;
use PHPUnit\Framework\TestCase;
use PrymeStudy\Connect\ConnectClient;
use PrymeStudy\Connect\ConnectConfig;

final class IdentityCardRequestTest extends TestCase
{
    public function testSubmitAndPollUseScopedAuthenticatedEndpoints(): void
    {
        $key = openssl_pkey_new(['private_key_type' => OPENSSL_KEYTYPE_EC, 'curve_name' => 'prime256v1']);
        self::assertNotFalse($key);
        openssl_pkey_export($key, $pem);
        $config = new ConnectConfig('ps_test', $pem, 'key_test',
            'https://auth.prymestudy.com/connect/v1/oauth/token', 'https://prymestudy.com',
            ['identity:write', 'identity:read']);
        $history = [];
        $stack = HandlerStack::create(new MockHandler([
            new Response(200, [], '{"access_token":"pct_test","expires_in":300}'),
            new Response(201, [], '{"request_id":17,"status":"submitted","replayed":false}'),
            new Response(200, [], '{"request_id":17,"status":"approved","processing_status":"pending"}'),
        ]));
        $stack->push(Middleware::history($history));
        $client = new ConnectClient($config, new Client(['handler' => $stack]));
        $payload = ['external_id'=>'student-1','matric_number'=>'PS/001',
            'academic_session'=>'2026/2027','academic'=>['institution'=>'EXAMPLE']];
        self::assertSame(17, $client->submitIdentityCardRequest($payload, 'photo', 'identity_key_123456')['request_id']);
        self::assertSame('approved', $client->getIdentityCardRequest(17)['status']);
        self::assertCount(3, $history);
        $request = $history[1]['request'];
        self::assertSame('/connect/v1/identity-card-requests', $request->getUri()->getPath());
        self::assertSame('identity_key_123456', $request->getHeaderLine('Idempotency-Key'));
        self::assertSame('Bearer pct_test', $request->getHeaderLine('Authorization'));
        self::assertSame(base64_encode('photo'), json_decode((string)$request->getBody(), true)['photo_base64']);
        self::assertSame('/connect/v1/identity-card-requests/17', $history[2]['request']->getUri()->getPath());
        $this->expectException(\InvalidArgumentException::class);
        $client->submitIdentityCardRequest($payload, '', 'identity_key_123456');
    }
}
