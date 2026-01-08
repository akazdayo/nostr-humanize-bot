import prompts
import nostr
import asyncio

def main():
    events = asyncio.run(nostr.get_events(1, 15))
    topics = prompts.check_topics(events)
    print(f"topic: {topics.topic}, users: {topics.users}")
    post = prompts.generate_post_with_topics(events, topics.topic)
    print(post)

if __name__ == "__main__":
    main()
