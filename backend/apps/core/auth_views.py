"""认证接口：登录签发 Token、获取当前用户、登出吊销 Token。

演示阶段使用 Django 内置 User + DRF TokenAuthentication，
不引入额外鉴权依赖。真实部署可替换为 LDAP / 机构 SSO。
"""
from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

# 演示账号对应的展示角色（与前端 SessionUser 契约一致）
ROLE_MAP = {
    'admin': '系统管理员',
    'demo': '护理主管',
}


def _user_payload(user, token: Token) -> dict:
    role = ROLE_MAP.get(user.username, '护理人员')
    return {
        'token': token.key,
        'user': {
            'name': user.get_full_name() or user.username,
            'role': role,
            'account': user.username,
            'isStaff': user.is_staff,
        },
    }


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """账号密码登录，成功后签发/复用访问令牌。"""
    account = (request.data.get('account') or '').strip()
    password = request.data.get('password') or ''
    if not account or not password:
        return Response(
            {'detail': '请输入账号与密码'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    user = authenticate(request, username=account, password=password)
    if user is None or not user.is_active:
        return Response(
            {'detail': '账号或密码不正确'},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    token, _ = Token.objects.get_or_create(user=user)
    return Response(_user_payload(user, token))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    """返回当前登录用户信息（供前端恢复会话）。"""
    token = request.auth if isinstance(request.auth, Token) else None
    return Response(_user_payload(request.user, token))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """吊销当前令牌，使其立即失效。"""
    if isinstance(request.auth, Token):
        request.auth.delete()
    return Response({'detail': '已退出登录'})
