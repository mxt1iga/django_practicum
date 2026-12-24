from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Category, Comment, Location, Post


class PublishedPostManagerTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='author', password='pass12345')
        self.category = Category.objects.create(
            title='Категория',
            description='Описание',
            slug='category',
        )

    def create_post(self, **kwargs):
        defaults = {
            'title': 'Пост',
            'text': 'Текст',
            'pub_date': timezone.now(),
            'author': self.author,
            'category': self.category,
        }
        defaults.update(kwargs)
        return Post.objects.create(**defaults)

    def test_published_returns_only_visible_posts(self):
        visible = self.create_post()
        self.create_post(pub_date=timezone.now() + timedelta(days=1))
        self.create_post(is_published=False)
        hidden_category = Category.objects.create(
            title='Скрытая',
            description='Описание',
            slug='hidden',
            is_published=False,
        )
        self.create_post(category=hidden_category)

        self.assertQuerySetEqual(
            Post.published.all(), [visible], transform=lambda x: x
        )


class IndexViewTests(TestCase):
    def test_index_paginates_by_ten(self):
        author = User.objects.create_user(username='a', password='pass12345')
        category = Category.objects.create(
            title='К', description='Д', slug='k'
        )
        for i in range(25):
            Post.objects.create(
                title=f'Пост {i}',
                text='Текст',
                pub_date=timezone.now(),
                author=author,
                category=category,
            )
        response = self.client.get(reverse('blog:index'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['page_obj'].object_list), 10)
        self.assertEqual(response.context['page_obj'].paginator.num_pages, 3)


class CategoryViewTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='a', password='pass12345')
        self.category = Category.objects.create(
            title='К', description='Д', slug='k'
        )

    def test_hidden_category_returns_404(self):
        hidden = Category.objects.create(
            title='Скрытая',
            description='Д',
            slug='hidden',
            is_published=False,
        )
        response = self.client.get(
            reverse('blog:category_posts', args=[hidden.slug])
        )
        self.assertEqual(response.status_code, 404)


class PostDetailTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='a', password='pass12345')
        self.category = Category.objects.create(
            title='К', description='Д', slug='k'
        )

    def test_unpublished_post_returns_404_for_anonymous(self):
        post = Post.objects.create(
            title='Скрытый',
            text='Текст',
            pub_date=timezone.now(),
            author=self.author,
            category=self.category,
            is_published=False,
        )
        response = self.client.get(reverse('blog:post_detail', args=[post.pk]))
        self.assertEqual(response.status_code, 404)

    def test_unpublished_post_visible_to_author(self):
        post = Post.objects.create(
            title='Скрытый',
            text='Текст',
            pub_date=timezone.now(),
            author=self.author,
            category=self.category,
            is_published=False,
        )
        self.client.login(username='a', password='pass12345')
        response = self.client.get(reverse('blog:post_detail', args=[post.pk]))
        self.assertEqual(response.status_code, 200)


class PostCreateEditDeleteTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='a', password='pass12345')
        self.other = User.objects.create_user(username='b', password='pass12345')
        self.category = Category.objects.create(
            title='К', description='Д', slug='k'
        )

    def test_create_requires_login(self):
        response = self.client.get(reverse('blog:create_post'))
        self.assertEqual(response.status_code, 302)

    def test_create_post_redirects_to_profile(self):
        self.client.login(username='a', password='pass12345')
        response = self.client.post(
            reverse('blog:create_post'),
            {
                'title': 'Новый пост',
                'text': 'Текст',
                'pub_date': timezone.now().strftime('%Y-%m-%dT%H:%M'),
                'category': self.category.pk,
            },
        )
        self.assertRedirects(response, reverse('profile', args=['a']))
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.get().author, self.user)

    def test_edit_redirects_non_author(self):
        post = Post.objects.create(
            title='Пост',
            text='Текст',
            pub_date=timezone.now(),
            author=self.user,
            category=self.category,
        )
        self.client.login(username='b', password='pass12345')
        response = self.client.get(reverse('blog:edit_post', args=[post.pk]))
        self.assertRedirects(
            response, reverse('blog:post_detail', args=[post.pk])
        )

    def test_delete_post(self):
        post = Post.objects.create(
            title='Пост',
            text='Текст',
            pub_date=timezone.now(),
            author=self.user,
            category=self.category,
        )
        self.client.login(username='a', password='pass12345')
        response = self.client.post(reverse('blog:delete_post', args=[post.pk]))
        self.assertRedirects(response, reverse('profile', args=['a']))
        self.assertEqual(Post.objects.count(), 0)


class CommentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='a', password='pass12345')
        self.other = User.objects.create_user(username='b', password='pass12345')
        self.category = Category.objects.create(
            title='К', description='Д', slug='k'
        )
        self.post = Post.objects.create(
            title='Пост',
            text='Текст',
            pub_date=timezone.now(),
            author=self.user,
            category=self.category,
        )

    def test_add_comment_requires_login(self):
        response = self.client.post(
            reverse('blog:add_comment', args=[self.post.pk]),
            {'text': 'Комментарий'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Comment.objects.count(), 0)

    def test_add_comment(self):
        self.client.login(username='a', password='pass12345')
        self.client.post(
            reverse('blog:add_comment', args=[self.post.pk]),
            {'text': 'Комментарий'},
        )
        self.assertEqual(Comment.objects.count(), 1)

    def test_edit_comment_author_only(self):
        comment = Comment.objects.create(
            text='Текст', author=self.user, post=self.post
        )
        self.client.login(username='b', password='pass12345')
        response = self.client.post(
            reverse(
                'blog:edit_comment', args=[self.post.pk, comment.pk]
            ),
            {'text': 'Изменён'},
        )
        self.assertRedirects(
            response, reverse('blog:post_detail', args=[self.post.pk])
        )
        comment.refresh_from_db()
        self.assertEqual(comment.text, 'Текст')


class ProfileViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='a', password='pass12345')
        self.category = Category.objects.create(
            title='К', description='Д', slug='k'
        )

    def test_owner_sees_unpublished_posts(self):
        Post.objects.create(
            title='Скрытый',
            text='Текст',
            pub_date=timezone.now(),
            author=self.user,
            category=self.category,
            is_published=False,
        )
        self.client.login(username='a', password='pass12345')
        response = self.client.get(reverse('profile', args=['a']))
        self.assertEqual(len(response.context['page_obj']), 1)

    def test_visitor_sees_only_published(self):
        Post.objects.create(
            title='Скрытый',
            text='Текст',
            pub_date=timezone.now(),
            author=self.user,
            category=self.category,
            is_published=False,
        )
        response = self.client.get(reverse('profile', args=['a']))
        self.assertEqual(len(response.context['page_obj']), 0)
